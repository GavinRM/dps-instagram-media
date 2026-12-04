# dps-instagram-media

Public image hosting + build toolkit for Diamond Pro Studio's scheduled Instagram carousels (@_diamondprostudio).

- [PLAYBOOK.md](PLAYBOOK.md): the daily autopilot (two posts a day at 8:30 AM and 2:30 PM ET, plus 11:30 AM on Tue/Thu/Sat, v3 look).
- [COMMENTS.md](COMMENTS.md): the hourly comment-reply task.
- `tool/v3.py` + `tool/textures.py`: the current carousel generator. `tool/make_post.py` is the older v2 generator.
- `posts/log.json` records every post, `posts/post_types.json` the 31 post types.

Photos are free Unsplash photos, credited in each caption.
