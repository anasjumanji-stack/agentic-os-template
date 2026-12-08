---
description: Monthly content plan, one post per publishing day · خطة محتوى شهرية
argument-hint: [month] [posts per week] [platforms]
---

Act as @marketing (read `agents/marketing.md` first, then the files in its Memory Scope).

Request: $ARGUMENTS

1. Load `social-media-manager` and `content-strategy`.
2. Read `data/projects/marketing/results.md`; repeat what worked, drop what did not.
   If it is empty, say so and plan a test month instead.
3. Default if not given: next month, 4 posts a week, Instagram + TikTok.
4. Mix the angles: problem/solution, how-to, bundle, gift, customer question (no fake
   reviews), behind the scenes. Cover every product in the context file across the month.
5. Output a table: date, platform, product, angle, hook, format (reel/carousel/story/post).
   Note local holidays or occasions in that month only if you are sure of the date.
6. Save to `data/projects/marketing/<YYYY-MM>-calendar.md` and log one line. Post nothing.
