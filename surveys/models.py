from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Survey(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class Question(models.Model):
    class QuestionType(models.TextChoices):
        SINGLE_CHOICE = 'single', 'Single Choice'
        MULTIPLE_CHOICE = 'multiple', 'Multiple Choice'
        TEXT_ANSWER = 'text', 'Text Answer'

    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QuestionType.choices, default=QuestionType.SINGLE_CHOICE)

    def __str__(self):
        return self.text


class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=255)

    def __str__(self):
        return self.text


class UserResponse(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='responses')
    selected_option = models.ForeignKey(AnswerOption, on_delete=models.CASCADE,
                                        null=True, blank=True, related_name='responses')
    text_response = models.TextField(blank=True, default="")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Ответ пользователя {self.user if self.user else 'Аноним'} на вопрос {self.question.id}"
