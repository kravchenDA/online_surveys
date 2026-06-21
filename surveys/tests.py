from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from datetime import date

from .models import Survey, Question, AnswerOption, UserResponse
from .serializers import SurveySerializer, QuestionSerializer

User = get_user_model()


class SurveyModelTest(TestCase):

    def setUp(self):
        self.survey = Survey.objects.create(
            title="Тестовый опрос",
            description="Описание опроса",
            start_date=date(2026, 6, 1),
            end_date=date(2026, 7, 1),
            is_active=True
        )

    def test_survey_creation(self):
        self.assertEqual(self.survey.title, "Тестовый опрос")
        self.assertEqual(self.survey.description, "Описание опроса")
        self.assertTrue(self.survey.is_active)

    def test_survey_str_method(self):
        self.assertEqual(str(self.survey), "Тестовый опрос")

    def test_survey_default_values(self):
        survey2 = Survey.objects.create(
            title="Survey 2",
            start_date=date(2026, 6, 1)
        )
        self.assertFalse(survey2.is_active)  # default=False


class QuestionModelTest(TestCase):

    def setUp(self):
        self.survey = Survey.objects.create(
            title="Test Survey",
            start_date=date(2026, 6, 1)
        )
        self.question = Question.objects.create(
            survey=self.survey,
            text="Какой ваш любимый язык программирования?",
            question_type="single"
        )

    def test_question_creation(self):
        self.assertEqual(self.question.question_type, "single")
        self.assertEqual(self.question.survey, self.survey)

    def test_question_str_method(self):
        self.assertEqual(
            str(self.question),
            "Какой ваш любимый язык программирования?"
        )


class AnswerOptionModelTest(TestCase):

    def setUp(self):
        self.survey = Survey.objects.create(
            title="Test",
            start_date=date(2026, 6, 1)
        )
        self.question = Question.objects.create(
            survey=self.survey,
            text="Question?",
            question_type="single"
        )
        self.option = AnswerOption.objects.create(
            question=self.question,
            text="Python"
        )

    def test_option_creation(self):
        self.assertEqual(self.option.text, "Python")
        self.assertEqual(self.option.question, self.question)

    def test_option_str_method(self):
        self.assertEqual(str(self.option), "Python")


class UserResponseModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="test123"
        )
        self.survey = Survey.objects.create(
            title="Test",
            start_date=date(2026, 6, 1)
        )
        self.question = Question.objects.create(
            survey=self.survey,
            text="Question?",
            question_type="single"
        )
        self.option = AnswerOption.objects.create(
            question=self.question,
            text="Option A"
        )
        self.response = UserResponse.objects.create(
            question=self.question,
            selected_option=self.option,
            user=self.user
        )

    def test_response_creation(self):
        self.assertEqual(self.response.user, self.user)
        self.assertEqual(self.response.selected_option, self.option)

    def test_text_response(self):
        text_question = Question.objects.create(
            survey=self.survey,
            text="Text question?",
            question_type="text"
        )
        text_response = UserResponse.objects.create(
            question=text_question,
            text_response="My answer",
            user=self.user
        )
        self.assertEqual(text_response.text_response, "My answer")
        self.assertIsNone(text_response.selected_option)


class SurveyAPITest(APITestCase):

    def setUp(self):
        self.client = APIClient()

        self.admin_user = User.objects.create_user(
            username="admin",
            password="admin123",
            is_staff=True,
            is_superuser=True
        )
        self.regular_user = User.objects.create_user(
            username="user",
            password="user123"
        )

        self.admin_token = Token.objects.create(user=self.admin_user)
        self.user_token = Token.objects.create(user=self.regular_user)

        self.survey = Survey.objects.create(
            title="Existing Survey",
            description="Description",
            start_date=date(2026, 6, 1),
            end_date=date(2026, 7, 1),
            is_active=True
        )

    def test_create_survey_as_admin(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.admin_token.key
        )

        data = {
            "title": "New Survey",
            "description": "New Description",
            "start_date": "2026-06-08",
            "end_date": "2026-07-08",
            "is_active": True
        }

        response = self.client.post(
            reverse('survey-list'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Survey.objects.count(), 2)
        self.assertEqual(Survey.objects.last().title, "New Survey")

    def test_create_survey_as_user_forbidden(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        data = {
            "title": "New Survey",
            "description": "Description",
            "start_date": "2026-06-08",
            "end_date": "2026-07-08",
            "is_active": True
        }

        response = self.client.post(
            reverse('survey-list'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_surveys(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        response = self.client.get(reverse('survey-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_survey(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        response = self.client.get(
            reverse('survey-detail', args=[self.survey.id])
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Existing Survey")

    def test_update_survey_as_admin(self):
        """PATCH /api/surveys/{id}/ - Админ может обновлять"""
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.admin_token.key
        )

        data = {"title": "Updated Survey"}
        response = self.client.patch(
            reverse('survey-detail', args=[self.survey.id]),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.title, "Updated Survey")

    def test_delete_survey_as_admin(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.admin_token.key
        )

        response = self.client.delete(
            reverse('survey-detail', args=[self.survey.id])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Survey.objects.count(), 0)

    def test_filter_surveys_by_question_text(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        survey_with_keyword = Survey.objects.create(
            title="Survey about Innoclass",
            start_date=date(2026, 6, 1),
            is_active=True
        )
        Question.objects.create(
            survey=survey_with_keyword,
            text="Why choose Innoclass?",
            question_type="single"
        )

        survey_without_keyword = Survey.objects.create(
            title="Other Survey",
            start_date=date(2026, 6, 1),
            is_active=True
        )
        Question.objects.create(
            survey=survey_without_keyword,
            text="What is Python?",
            question_type="single"
        )

        response = self.client.get(
            f"{reverse('survey-list')}?question_text=Innoclass"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], "Survey about Innoclass")

    def test_filter_surveys_by_question_type(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        survey_single = Survey.objects.create(
            title="Single Choice Survey",
            start_date=date(2026, 6, 1),
            is_active=True
        )
        Question.objects.create(
            survey=survey_single,
            text="Question 1",
            question_type="single"
        )

        survey_multiple = Survey.objects.create(
            title="Multiple Choice Survey",
            start_date=date(2026, 6, 1),
            is_active=True
        )
        Question.objects.create(
            survey=survey_multiple,
            text="Question 2",
            question_type="multiple"
        )

        response = self.client.get(
            f"{reverse('survey-list')}?question_type=single"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], "Single Choice Survey")

    def test_sorting_surveys_by_date(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        Survey.objects.all().delete()

        survey1 = Survey.objects.create(
            title="Survey 1",
            start_date=date(2026, 1, 1),
            is_active=True
        )
        survey2 = Survey.objects.create(
            title="Survey 2",
            start_date=date(2026, 6, 1),
            is_active=True
        )
        survey3 = Survey.objects.create(
            title="Survey 3",
            start_date=date(2026, 3, 1),
            is_active=True
        )

        response = self.client.get(
            f"{reverse('survey-list')}?ordering=start_date"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['title'], "Survey 1")  # 2026-01-01
        self.assertEqual(response.data[-1]['title'], "Survey 2")  # 2026-06-01

        response = self.client.get(
            f"{reverse('survey-list')}?ordering=-start_date"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['title'], "Survey 2")  # 2026-06-01
        self.assertEqual(response.data[-1]['title'], "Survey 1")  # 2026-01-01

    def test_survey_statistics(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        question = Question.objects.create(
            survey=self.survey,
            text="Question?",
            question_type="single"
        )
        option1 = AnswerOption.objects.create(
            question=question,
            text="Option 1"
        )
        option2 = AnswerOption.objects.create(
            question=question,
            text="Option 2"
        )

        UserResponse.objects.create(
            question=question,
            selected_option=option1,
            user=self.regular_user
        )
        UserResponse.objects.create(
            question=question,
            selected_option=option1,
            user=self.admin_user
        )
        UserResponse.objects.create(
            question=question,
            selected_option=option2,
            user=self.regular_user
        )

        response = self.client.get(
            reverse('survey-statistics', args=[self.survey.id])
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['total_responses'], 3)


class QuestionAPITest(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.admin_user = User.objects.create_user(
            username="admin",
            password="admin123",
            is_staff=True
        )
        self.admin_token = Token.objects.create(user=self.admin_user)
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.admin_token.key
        )

        self.survey = Survey.objects.create(
            title="Test Survey",
            start_date=date(2026, 6, 1),
            is_active=True
        )

    def test_create_question(self):
        data = {
            "survey": self.survey.id,
            "text": "New Question?",
            "question_type": "single"
        }

        response = self.client.post(
            reverse('question-list'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Question.objects.count(), 1)

    def test_filter_questions_by_survey(self):
        Question.objects.create(
            survey=self.survey,
            text="Q1",
            question_type="single"
        )
        Question.objects.create(
            survey=self.survey,
            text="Q2",
            question_type="multiple"
        )

        response = self.client.get(
            f"{reverse('question-list')}?survey_id={self.survey.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)


class UserAPITest(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.admin_user = User.objects.create_user(
            username="admin",
            password="admin123",
            is_staff=True
        )
        self.admin_token = Token.objects.create(user=self.admin_user)

        self.regular_user = User.objects.create_user(
            username="user1",
            password="user123"
        )
        self.user_token = Token.objects.create(user=self.regular_user)

    def test_register_user(self):
        data = {
            "username": "newuser",
            "password": "newpass123",
            "password2": "newpass123",
            "email": "new@test.com"
        }

        response = self.client.post(
            reverse('register'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 3)

    def test_login(self):
        data = {"username": "user1", "password": "user123"}

        response = self.client.post(
            reverse('login'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_logout(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_change_password(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        data = {
            "old_password": "user123",
            "new_password": "newpassword123"
        }

        response = self.client.post(
            reverse('change-password'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        login_response = self.client.post(
            reverse('login'),
            {"username": "user1", "password": "newpassword123"},
            format='json'
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)


class AnswerOptionAPITest(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.admin_user = User.objects.create_user(
            username="admin",
            password="admin123",
            is_staff=True
        )
        self.admin_token = Token.objects.create(user=self.admin_user)
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.admin_token.key
        )

        self.survey = Survey.objects.create(
            title="Test",
            start_date=date(2026, 6, 1)
        )
        self.question = Question.objects.create(
            survey=self.survey,
            text="Question?",
            question_type="single"
        )

    def test_create_answer_option(self):
        data = {
            "question": self.question.id,
            "text": "Python"
        }

        response = self.client.post(
            reverse('answeroption-list'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(AnswerOption.objects.count(), 1)


class UserResponseAPITest(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="user1",
            password="user123"
        )
        self.user_token = Token.objects.create(user=self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.user_token.key
        )

        self.survey = Survey.objects.create(
            title="Test",
            start_date=date(2026, 6, 1)
        )
        self.question = Question.objects.create(
            survey=self.survey,
            text="Question?",
            question_type="single"
        )
        self.option = AnswerOption.objects.create(
            question=self.question,
            text="Option A"
        )

    def test_create_user_response(self):
        data = {
            "question": self.question.id,
            "selected_option": self.option.id
        }

        response = self.client.post(
            reverse('userresponse-list'),
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UserResponse.objects.count(), 1)
        self.assertEqual(UserResponse.objects.first().user, self.user)

