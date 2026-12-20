# Feature inventory

Repository scan of Flask route decorators, Jinja templates and static JavaScript. Counts below are source counts. Template controls include shared/reused markup and may be repeated in rendered pages. They do not certify successful use.

- Route operations: **98** (89 unique paths, including WSGI health routes)
- HTML templates: **64**
- Form tags: **29**
- Button tags: **132**
- Anchor tags: **186**
- Input tags: **95**
- Static JS files: **2**

## Route-to-feature inventory

Each Flask route is listed as a method and path. Authentication is the presence of the `login_required` decorator only. CSRF, resource ownership and role semantics need handler-specific tests. Template association must be checked in handler code.

| Method | Path | Handler | Auth decorator | Source line |
|---|---|---|---|---|
| GET | `/welcome` | `welcome` | none | app.py:735 |
| GET | `/api/csrf-token` | `api_csrf_token` | none | app.py:740 |
| GET | `/private/question-images/<int:user_id>/<filename>` | `serve_private_question_image` | yes | app.py:747 |
| GET | `/private/shorts-images/<int:user_id>/<filename>` | `serve_private_short_image` | yes | app.py:755 |
| GET | `/api/check_session` | `check_session` | none | app.py:762 |
| GET | `/api/notifications` | `api_notifications` | none | app.py:775 |
| GET | `/api/today_questions` | `api_today_questions` | none | app.py:856 |
| GET | `/api/shorts/videos` | `get_ai_shorts_videos` | yes | app.py:948 |
| POST | `/api/shorts/clear` | `clear_ai_shorts` | yes | app.py:1034 |
| POST | `/api/generate_shorts` | `api_generate_shorts` | none | app.py:1301 |
| POST | `/api/generate` | `generate_ai_question` | yes | app.py:1400 |
| POST | `/api/shorts/upload` | `upload_ai_short_question` | yes | app.py:1414 |
| POST | `/api/shorts/<video_id>/action` | `update_ai_short_action` | yes | app.py:1478 |
| GET | `/logo.png` | `logo_image` | none | app.py:1497 |
| GET | `/privacy` | `privacy` | none | app.py:1511 |
| GET | `/terms` | `terms` | none | app.py:1515 |
| GET | `/support` | `support` | none | app.py:1519 |
| GET | `/research` | `research` | none | app.py:1523 |
| GET | `/notifications` | `notifications` | yes | app.py:1528 |
| POST | `/mark_notification_read/<int:notification_id>` | `mark_notification_read` | yes | app.py:1646 |
| GET | `/today_questions` | `today_questions` | yes | app.py:1652 |
| GET | `/past_questions` | `past_questions` | none | app.py:1684 |
| GET | `/reminders` | `reminders` | yes | app.py:1733 |
| GET | `/` | `index` | none | app.py:1749 |
| POST | `/set_reminder/<int:question_id>` | `set_reminder` | yes | app.py: route registration updated |
| GET | `/register` | `register` | none | app.py:1941 |
| POST | `/register` | `register` | none | app.py:1941 |
| POST | `/api/social_login` | `api_social_login` | none | app.py:2015 |
| GET | `/login` | `login` | none | app.py:2093 |
| POST | `/login` | `login` | none | app.py:2093 |
| GET | `/welcome_options` | `welcome_options` | yes | app.py:2139 |
| GET | `/welcome_after_login` | `welcome_after_login` | yes | app.py:2146 |
| GET | `/hedefleyici` | `hedefleyici` | yes | app.py:2151 |
| GET | `/kitaplarim` | `kitaplarim` | yes | app.py:2305 |
| GET | `/gorevlerim` | `gorevlerim` | yes | app.py:2311 |
| GET | `/timer` | `timer` | yes | app.py:2379 |
| GET | `/listening` | `listening` | yes | app.py:2499 |
| POST | `/mark_listening_watched` | `mark_listening_watched` | yes | app.py:2505 |
| GET | `/profile` | `profile` | yes | app.py:2518 |
| POST | `/profile` | `profile` | yes | app.py:2518 |
| POST | `/logout` | `logout` | yes | app.py:2592 |
| GET | `/add_question` | `add_question` | yes | app.py:2598 |
| POST | `/add_question` | `add_question` | yes | app.py:2598 |
| GET | `/edit_question/<int:question_id>` | `edit_question` | yes | app.py:2698 |
| POST | `/edit_question/<int:question_id>` | `edit_question` | yes | app.py:2698 |
| GET | `/view_today_question/<int:question_id>` | `view_today_question` | yes | app.py:2723 |
| GET | `/view_question/<int:question_id>` | `view_question` | yes | app.py:2738 |
| GET | `/api/dashboard` | `api_dashboard` | yes | app.py:2812 |
| GET | `/api/category_questions/<int:category_id>` | `api_category_questions` | yes | app.py:2912 |
| GET | `/api/categories` | `api_categories` | yes | app.py:2940 |
| GET | `/ai_quiz` | `ai_quiz_home` | yes | app.py:2953 |
| POST | `/generate_ai_quiz` | `generate_ai_quiz` | yes | app.py:2958 |
| POST | `/add_note/<int:question_id>` | `add_note` | yes | app.py:3113 |
| GET | `/ai_shorts` | `ai_shorts` | yes | app.py:3149 |
| POST | `/api/save_short_to_pool` | `save_short_to_pool` | yes | app.py:3156 |
| GET | `/api/shorts_feed` | `shorts_feed` | yes | app.py:3206 |
| POST | `/delete_question/<int:question_id>` | `delete_question` | yes | app.py:3211 |
| POST | `/mark_completed/<int:question_id>` | `mark_completed` | yes | app.py:3306 |
| GET | `/api/settings` | `api_settings` | yes | app.py:3311 |
| POST | `/api/settings` | `api_settings` | yes | app.py:3311 |
| GET | `/settings` | `settings` | yes | app.py:3380 |
| GET | `/category/<int:category_id>` | `category_questions` | yes | app.py:3385 |
| GET | `/favorites` | `favorites` | yes | app.py:3429 |
| POST | `/toggle_favorite/<int:question_id>` | `toggle_favorite` | yes | app.py:3470 |
| GET | `/get_reminders` | `get_reminders` | yes | app.py:3501 |
| POST | `/delete_reminder/<int:reminder_id>` | `delete_reminder` | yes | app.py:3527 |
| GET | `/forgot_password` | `forgot_password` | none | app.py:3594 |
| POST | `/forgot_password` | `forgot_password` | none | app.py:3594 |
| POST | `/save_pomodoro` | `save_pomodoro` | yes | app.py:3626 |
| GET | `/login/google` | `login_google` | none | app.py:3645 |
| GET | `/login/google/authorize` | `google_authorize` | none | app.py:3650 |
| POST | `/verify_security` | `verify_security` | none | app.py:3689 |
| GET | `/reset_password/<token>` | `reset_password` | none | app.py:3707 |
| POST | `/reset_password/<token>` | `reset_password` | none | app.py:3707 |
| GET | `/report` | `report` | yes | app.py:3737 |
| GET | `/pomodoro_settings` | `pomodoro_settings` | yes | app.py:3779 |
| POST | `/hide_question/<int:question_id>` | `hide_question` | yes | app.py:3784 |
| GET | `/progress_report` | `progress_report` | yes | app.py:3799 |
| GET | `/progress` | `progress` | yes | app.py:3875 |
| POST | `/add_task` | `add_task` | yes | app.py:4048 |
| POST | `/update_book_progress/<int:book_id>` | `update_book_progress` | yes | app.py:4094 |
| POST | `/add_quote/<int:book_id>` | `add_quote` | yes | app.py:4124 |
| POST | `/add_book` | `add_book` | yes | app.py:4162 |
| GET | `/edit_task/<int:task_id>` | `edit_task` | yes | app.py:4195 |
| POST | `/edit_task/<int:task_id>` | `edit_task` | yes | app.py:4195 |
| POST | `/delete_task` | `delete_task` | yes | app.py:4223 |
| GET | `/get_task/<int:task_id>` | `get_task` | yes | app.py:4242 |
| POST | `/edit_task_modal` | `edit_task_modal` | yes | app.py:4257 |
| POST | `/complete_task/<int:task_id>` | `complete_task` | yes | app.py:4282 |
| POST | `/update_repeat_count/<int:question_id>` | `update_repeat_count` | yes | app.py:4297 |
| POST | `/mark_failed/<int:question_id>` | `mark_failed` | yes | app.py:4302 |
| GET | `/next_question/<int:current_id>` | `next_question` | yes | app.py:4391 |
| POST | `/send-message` | `send_message` | yes | app.py:4472 |
| GET | `/soru-coz` | `soru_coz` | yes | app.py:4601 |
| POST | `/api/solve-image` | `solve_image` | yes | app.py:4607 |
| POST | `/api/save-solved-question` | `save_solved_question` | yes | app.py:4696 |
| GET | `/health/live` | `live` | none | wsgi.py:11 |
| GET | `/health/ready` | `ready` | none | wsgi.py:16 |

## Feature families and verification status

| Feature family | Repository evidence | Current verification | Remaining evidence |
|---|---|---|---|
| Account and sessions | register, login, logout, social login, profile, settings, forgot/reset password | Registration, login/logout and validation were browser checked with synthetic user; security/auth contracts automated | Profile edits, password reset, session expiry and real OAuth not browser-verified |
| Question bank | add/edit/view/delete, category, search/filter routes, private image serving | Create/upload/read/delete and owner access browser checked; isolated authorization tests | Full edit/search/filter/pagination and large/empty datasets not checked |
| Learning/repetition | today/past/reminders, repeat stage, failed, progress routes | Repeat stage CAS, stale replay, user isolation verified in tests and browser | Full schedule/timezone and reminder UI scenarios not checked |
| Dashboard/statistics | dashboard, report/progress routes and API | Dashboard responsive route loaded at tested widths; SQLite date fix | Metric-by-metric comparison against DB fixtures and date filters not complete |
| AI features | Gemini helper call paths, quiz, shorts, image solve, chat | Mock quiz/short image browser path; API mock tests for Gemini helper | Every AI flow/schema/error/loading path not covered; no live provider test |
| Academic research UI | `/research`, report/progress templates | Research page displays six accuracy values calculated from `data/research_summary.json`; local rendering test passed | Full chart integration and automatic synchronization with experiment outputs remain incomplete |
| Books/tasks/quotes/listening/pomodoro | corresponding routes and templates | Route inventoried only | CRUD and business rules not comprehensively browser tested |
| Notifications | notifications API/page, read marker | Route inventoried; limited automated checks | Read/unread, owner isolation and UI state not fully tested |
| Help/legal/support | privacy, terms, support routes | Public smoke in earlier Phase reports | Link-by-link current browser validation not completed |
| Admin and roles | users template exists, no confirmed authorization role model in this scan | NOT VERIFIED | Determine actual role model and test access control before release |
| Files and scheduler | private question/short image routes; `run_scheduler.py` | Private upload owner/read/delete and shorts auth browser checked | Persistence restart, backup/restore, scheduler timing/restart not verified |

## Source counts and interpretation

The source inventory counts button/form/link/input tags, not distinct user-visible controls. Event handler count is intentionally omitted because inline handlers, dynamically generated listeners and third-party scripts make raw source counts misleading. API routes are operations, so GET+POST on one path count separately.

Machine-readable route listing: `evidence/route_inventory.json`.
## Template-by-template source inventory

These are the 64 HTML files under 	emplates/. Counts are literal source tags, not rendered or unique controls. Shared includes can render more than once. This is a static inventory and does not imply every interaction has browser evidence.

| Template | Forms | Buttons | Anchors | Inputs |
|---|---:|---:|---:|---:|
| `templates/add_book.html` | 1 | 1 | 1 | 4 |
| `templates/add_question.html` | 1 | 2 | 3 | 6 |
| `templates/add_task.html` | 1 | 1 | 1 | 3 |
| `templates/add_ted_talk.html` | 1 | 1 | 1 | 5 |
| `templates/ai_quiz.html` | 0 | 3 | 1 | 0 |
| `templates/ai_shorts.html` | 0 | 3 | 1 | 0 |
| `templates/base_no_nav.html` | 0 | 1 | 0 | 0 |
| `templates/base.html` | 0 | 4 | 0 | 0 |
| `templates/category_questions.html` | 1 | 2 | 4 | 1 |
| `templates/chat.html` | 1 | 3 | 4 | 0 |
| `templates/components/chatbot_widget.html` | 1 | 3 | 0 | 0 |
| `templates/components/footer.html` | 0 | 0 | 7 | 0 |
| `templates/components/header_modern.html` | 0 | 1 | 4 | 0 |
| `templates/components/navbar.html` | 1 | 2 | 6 | 1 |
| `templates/components/side_menu_hedef.html` | 0 | 0 | 2 | 0 |
| `templates/components/side_menu_takip.html` | 0 | 0 | 5 | 0 |
| `templates/components/side_menu.html` | 0 | 0 | 5 | 0 |
| `templates/components/sidebar_main.html` | 0 | 0 | 10 | 0 |
| `templates/components/sidebar_modern.html` | 1 | 3 | 11 | 1 |
| `templates/daily_questions.html` | 0 | 0 | 1 | 0 |
| `templates/edit_question.html` | 1 | 1 | 1 | 1 |
| `templates/edit_task.html` | 1 | 1 | 1 | 3 |
| `templates/error.html` | 0 | 0 | 1 | 0 |
| `templates/favorites.html` | 0 | 1 | 2 | 0 |
| `templates/forgot_password_security.html` | 1 | 2 | 1 | 3 |
| `templates/forgot_password.html` | 1 | 2 | 1 | 2 |
| `templates/gorevlerim_add_task.html` | 1 | 1 | 1 | 3 |
| `templates/gorevlerim.html` | 2 | 13 | 1 | 6 |
| `templates/hedefleyici.html` | 0 | 4 | 5 | 1 |
| `templates/index.html` | 0 | 1 | 7 | 0 |
| `templates/kitaplarim.html` | 4 | 18 | 0 | 11 |
| `templates/listening.html` | 0 | 1 | 0 | 0 |
| `templates/login.html` | 1 | 2 | 6 | 4 |
| `templates/notifications.html` | 0 | 1 | 4 | 0 |
| `templates/past_questions.html` | 0 | 0 | 2 | 0 |
| `templates/pomodoro_settings.html` | 1 | 1 | 0 | 8 |
| `templates/privacy.html` | 0 | 0 | 1 | 0 |
| `templates/profile.html` | 1 | 2 | 1 | 10 |
| `templates/progress_report.html` | 0 | 0 | 0 | 0 |
| `templates/question_detail.html` | 1 | 5 | 1 | 1 |
| `templates/register.html` | 1 | 2 | 2 | 11 |
| `templates/reminders.html` | 0 | 2 | 1 | 0 |
| `templates/report.html` | 0 | 0 | 0 | 0 |
| `templates/research.html` | 0 | 0 | 1 | 0 |
| `templates/reset_password.html` | 1 | 2 | 1 | 3 |
| `templates/revise_me.html` | 0 | 0 | 1 | 0 |
| `templates/settings.html` | 0 | 1 | 4 | 3 |
| `templates/shorts_feed.html` | 0 | 5 | 0 | 0 |
| `templates/sidebar_main.html` | 0 | 0 | 8 | 0 |
| `templates/soru_coz.html` | 1 | 4 | 0 | 1 |
| `templates/support.html` | 0 | 0 | 1 | 0 |
| `templates/task_timer.html` | 0 | 9 | 1 | 0 |
| `templates/tasks.html` | 0 | 3 | 3 | 0 |
| `templates/ted_talks.html` | 0 | 1 | 0 | 0 |
| `templates/terms.html` | 0 | 0 | 1 | 0 |
| `templates/timer.html` | 0 | 5 | 6 | 3 |
| `templates/today_questions.html` | 0 | 0 | 2 | 0 |
| `templates/users.html` | 0 | 0 | 0 | 0 |
| `templates/view_question.html` | 1 | 6 | 5 | 0 |
| `templates/view_today_question.html` | 1 | 5 | 2 | 0 |
| `templates/welcome_after_login.html` | 0 | 0 | 2 | 0 |
| `templates/welcome_new.html` | 0 | 0 | 27 | 0 |
| `templates/welcome_options.html` | 0 | 0 | 2 | 0 |
| `templates/welcome.html` | 0 | 1 | 13 | 0 |


