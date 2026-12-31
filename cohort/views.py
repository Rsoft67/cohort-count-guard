from django.shortcuts import render
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from cohort.data import VALUES
from cohort.guard import ask


class Question(serializers.Serializer):
    sex = serializers.MultipleChoiceField(choices=VALUES["sex"], required=False)
    age_group = serializers.MultipleChoiceField(choices=VALUES["age_group"], required=False)
    hospital = serializers.MultipleChoiceField(choices=VALUES["hospital"], required=False)
    diagnosis = serializers.MultipleChoiceField(choices=VALUES["diagnosis"], required=False)


class CountView(APIView):
    def post(self, request):
        question = Question(data=request.data)
        question.is_valid(raise_exception=True)
        if not request.session.session_key:
            request.session.create()
        return Response(ask(request.session.session_key, question.validated_data))


def page(request):
    return render(request, "page.html", {"values": VALUES})
