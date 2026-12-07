from django.shortcuts import render
from django.http import JsonResponse
from .models import CollegeQuery


def home(request):
    return render(request, 'chatbot/home.html')


def ask_question(request):
    if request.method == 'POST':
        question = request.POST.get('question', '').strip()

        try:
            query = CollegeQuery.objects.get(
                question__iexact=question
            )
            answer = query.answer
        except CollegeQuery.DoesNotExist:
            answer = "Sorry, I don't have an answer for that question."

        return JsonResponse({'answer': answer})

    return JsonResponse({'answer': 'Invalid request.'})