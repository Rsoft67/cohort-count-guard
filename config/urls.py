from django.urls import path

from cohort.views import CountView, page

urlpatterns = [path("", page), path("api/count/", CountView.as_view())]
