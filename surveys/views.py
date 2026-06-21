from django.contrib.auth.models import User
from rest_framework import viewsets, permissions, filters, generics, status
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework.views import APIView
from .permissions import IsAdminOrReadOnly, IsOwnerOrReadOnly
from rest_framework.decorators import action
from django_filters import rest_framework as django_filters
from django_filters import FilterSet, CharFilter
from rest_framework import filters as rest_filters


from .models import Survey, Question, AnswerOption, UserResponse
from .serializers import (
    SurveySerializer,
    QuestionSerializer,
    AnswerOptionSerializer,
    UserResponseSerializer,
    UserRegistrationSerializer,
    UserSerializer,
)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer

    def get_queryset(self):
        queryset = Question.objects.all()
        survey_id= self.request.query_params.get('survey_id')
        if survey_id is not None:
            queryset = queryset.filter(survey_id=survey_id)
        return queryset


class AnswerOptionViewSet(viewsets.ModelViewSet):
    queryset = AnswerOption.objects.all()
    serializer_class = AnswerOptionSerializer


class UserResponseViewSet(viewsets.ModelViewSet):
    queryset = UserResponse.objects.all()
    serializer_class = UserResponseSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        Token.objects.create(user=user)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)

        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Неверные учетные данные'}, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        request.user.auth_token.delete()
        return Response({'message': 'Выход из системы пройден успешно'}, status=status.HTTP_200_OK)


class SurveyFilter(FilterSet):
    question_type = CharFilter(field_name='questions__question_type')
    question_text = CharFilter(field_name='questions__text', lookup_expr='icontains')

    class Meta:
        model = Survey
        fields = ['question_type', 'question_text']


class SurveyViewSet(viewsets.ModelViewSet):
    queryset = Survey.objects.all()
    serializer_class = SurveySerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [django_filters.DjangoFilterBackend, rest_filters.OrderingFilter]  # <-- Исправлено
    filterset_class = SurveyFilter
    ordering_fields = ['start_date', 'end_date']

    @action(detail=True, methods=['get'])
    def answers(self, request, pk=None):
        survey = self.get_object()
        responses = UserResponse.objects.filter(question__survey=survey)
        serializer = UserResponseSerializer(responses, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def answers_by_question(self, request, pk=None):
        survey = self.get_object()
        question_id = request.query_params.get('question_id')

        if not question_id:
            return Response({"error": "Необходимо передать question_id"}, status=status.HTTP_400_BAD_REQUEST)

        if not Question.objects.filter(id=question_id, survey=survey).exists():
            return Response({"error": "Вопрос не найден в этом опросе"}, status=status.HTTP_404_NOT_FOUND)

        responses = UserResponse.objects.filter(question_id=question_id)
        serializer = UserResponseSerializer(responses, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        survey = self.get_object()
        questions = survey.questions.all()
        stats_data = []

        for question in questions:
            total_responses = question.responses.count()

            q_stat = {
                'question_id': question.id,
                'question_text': question.text,
                'question_type': question.question_type,
                'total_responses': total_responses
            }

            if question.question_type in ['single', 'multiple']:
                options_stats = []
                for option in question.answers.all():
                    count = option.responses.count()
                    percentage = round((count / total_responses * 100), 2) if total_responses > 0 else 0.0

                    options_stats.append({
                        'option_id': option.id,
                        'option_text': option.text,
                        'count': count,
                        'percentage': percentage
                    })
                q_stat['options'] = options_stats

            elif question.question_type == 'text':
                text_answers = question.responses.filter(
                    text_response__gt=''
                ).values_list('text_response', flat=True)
                q_stat['text_answers'] = list(text_answers)

            stats_data.append(q_stat)

        return Response(stats_data)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = Question.objects.all()
        survey_id = self.request.query_params.get('survey_id')
        if survey_id:
            qs = qs.filter(survey_id=survey_id)
        return qs


class AnswerOptionViewSet(viewsets.ModelViewSet):
    queryset = AnswerOption.objects.all()
    serializer_class = AnswerOptionSerializer
    permission_classes = [IsAdminOrReadOnly]


class UserResponseViewSet(viewsets.ModelViewSet):
    queryset = UserResponse.objects.all()
    serializer_class = UserResponseSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return User.objects.all()
        return User.objects.filter(id=user.id)

    def get_permissions(self):
        if self.action == 'list' or self.action == 'retrieve':
            permission_classes = [permissions.IsAuthenticated]
        elif self.action == 'destroy':
            permission_classes = [IsAdminOrReadOnly]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_destroy(self, instance):
        if instance == self.request.user:
            raise permissions.PermissionDenied("Вы не можете удалить свой собственный аккаунт")
        instance.delete()


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')

        if not user.check_password(old_password):
            return Response(
                {"error": "Неверный пароль"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            validate_password(new_password, user)
        except Exception as e:
            return Response(
                {"error": list(e.messages)},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()

        return Response(
            {"message": "Пароль успешно обновлен"},
            status=status.HTTP_200_OK
        )


class ResetPasswordView(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def post(self, request):
        user_id = request.data.get('user_id')
        new_password = request.data.get('new_password')

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "Пользователь не найден"},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            validate_password(new_password, user)
        except Exception as e:
            return Response(
                {"error": list(e.messages)},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()

        return Response(
            {"message": f"Пароль для пользователя {user.username} был сброшен"},
            status=status.HTTP_200_OK
        )