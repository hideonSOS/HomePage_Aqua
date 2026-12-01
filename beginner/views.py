from django.shortcuts import render

from input_page.models import BeginnerVideo, kanji_number


def beginner(request):
    videos = list(BeginnerVideo.objects.filter(is_active=True))
    for i, v in enumerate(videos, start=1):
        v.number_label = f"その{kanji_number(i)}"
    return render(request, 'beginner/beginner.html', {'videos': videos})
