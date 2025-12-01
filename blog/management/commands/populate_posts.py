from typing import Any
from blog.models import Post,Category
from django.core.management.base import BaseCommand
import random

class Command(BaseCommand):
    help = "This command inserts post data"

    def handle(self, *args: Any, **options: Any):
        # delete the existing data
        Post.objects.all().delete()

        titles = [
            "The Art of Staying Consistent",
            "How to Build Daily Discipline",
            "Small Habits, Big Results",
            "Finding Focus in a Noisy World",
            "Why Mindset Matters",
            "The Power of Starting Small",
            "Turning Challenges Into Strength",
            "Steps to Improve Your Productivity",
            "Creating a Better Morning Routine",
            "Learning From Your Failures",
            "How to Stay Motivated Long-Term",
            "Overcoming Self-Doubt",
            "The Secret to Personal Growth",
            "Why Goals Fail and How to Fix It",
            "A Simple Guide to Time Management",
            "Building Confidence Every Day",
            "The Beauty of Slow Progress",
            "Developing Mental Toughness",
            "How to Avoid Burnout",
            "Unlocking Your Best Self"
        ]

        contents = [
            "Consistency is not about being perfect every day, but showing up even on the days you don’t feel like it.",
            "Daily discipline grows when you make small promises to yourself and keep them.",
            "Tiny habits done regularly can transform your life more than big actions done rarely.",
            "Focus improves when you remove distractions and give your mind room to breathe.",
            "Your mindset shapes how you see every challenge and opportunity in life.",
            "Starting small helps you build confidence and steady progress over time.",
            "Every challenge teaches you something that becomes a strength later.",
            "Productivity is not about doing more, but doing what truly matters.",
            "A good morning routine sets the tone for the rest of your day.",
            "Failure is a powerful teacher—use it to grow, not to stop.",
            "Long-term motivation comes from knowing why you started in the first place.",
            "Self-doubt fades when you take action even when you feel unsure.",
            "Personal growth happens when you push yourself beyond your comfort zone.",
            "Goals fail when they’re unclear—make them simple, realistic, and specific.",
            "Time management becomes easier when you prioritize the important over the urgent.",
            "Confidence grows slowly with practice and small victories.",
            "Slow progress is still progress—keep moving forward.",
            "Mental toughness is built by facing difficult situations and not giving up.",
            "Burnout happens when you push without rest—balance is essential.",
            "Your best self is unlocked through discipline, patience, and consistent effort."
        ]

        images = [
            "https://picsum.photos/seed/consistency/800/400",
            "https://picsum.photos/seed/discipline/800/400",
            "https://picsum.photos/seed/habits/800/400",
            "https://picsum.photos/seed/focus/800/400",
            "https://picsum.photos/seed/mindset/800/400",
            "https://picsum.photos/seed/startsmall/800/400",
            "https://picsum.photos/seed/challenge/800/400",
            "https://picsum.photos/seed/productivity/800/400",
            "https://picsum.photos/seed/morning/800/400",
            "https://picsum.photos/seed/failure/800/400",
            "https://picsum.photos/seed/motivation/800/400",
            "https://picsum.photos/seed/selfdoubt/800/400",
            "https://picsum.photos/seed/growth/800/400",
            "https://picsum.photos/seed/goals/800/400",
            "https://picsum.photos/seed/time/800/400",
            "https://picsum.photos/seed/confidence/800/400",
            "https://picsum.photos/seed/progress/800/400",
            "https://picsum.photos/seed/mentaltoughness/800/400",
            "https://picsum.photos/seed/balance/800/400",
            "https://picsum.photos/seed/bestself/800/400"
        ]

        # insert data
        for title, content, image_url in zip(titles, contents, images):   
        # Does this:

        # Take one title

        # Take one content

        # Take one image URL
            categories = Category.objects.all()
        # And combine them into a single post.
            category = random.choice(categories)
            Post.objects.create(# ADDS ONE NEW ROW TO YOUR DATABASE , POSTS.OBJECT=> THE TOOL THAT TALKS TO THE DATABASE FOR THE POST TABLE
                title=title,
                content=content,
                image_url=image_url,
                category = category
            )# THIS IS A LINE INSERTING DATA INTO THE DATABASE

        self.stdout.write(self.style.SUCCESS("✔ Completed inserting data!"))
