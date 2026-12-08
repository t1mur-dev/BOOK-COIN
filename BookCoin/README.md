# BookCoin MVP — starter project

BookCoin is a university learning platform prototype. This archive contains a runnable FastAPI backend starter, PostgreSQL configuration, and a small Flutter starter screen.

## Included
- FastAPI API with health check, books, reading records, reviews, questions, coin ledger, rewards
- SQLAlchemy 2 models and PostgreSQL support
- Server-side coin issuance with an idempotency key
- Review + at least 5 questions validation before a reading can be approved
- Docker Compose for API + PostgreSQL
- Flutter starter UI that calls the API health endpoint
- `.env.example` and setup instructions

## Important
This is an MVP starter, not a production-ready deployment. Before real student data or payouts are used, add institutional SSO, email/phone verification, rate limiting, audit logging, migrations, tests, backups, and a reviewed payout/anti-fraud workflow. Do not store real passwords in plain text.

## Run backend locally
1. Install Python 3.11+.
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```
3. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.
4. Start PostgreSQL, or use Docker Compose:
   ```bash
   docker compose up --build
   ```
5. API docs: http://localhost:8000/docs

## Run Flutter starter
1. Install Flutter SDK.
2. Create a Flutter project, or from this folder run:
   ```bash
   cd mobile
   flutter create .
   flutter pub get
   flutter run
   ```
   The starter uses `http://10.0.2.2:8000` for Android emulator access. For a physical device, change `apiBaseUrl` in `lib/main.dart` to your computer's LAN IP.

## Initial API routes
- `GET /health`
- `GET /books`
- `POST /books` (prototype; admin authorization must be added before public deployment)
- `POST /readings`
- `POST /readings/{reading_id}/review`
- `POST /readings/{reading_id}/approve`
- `GET /me/coins`
- `POST /rewards`

For a real release, replace `create_all()` with Alembic migrations and add automated tests.


## Expanded 27-file package

This archive retains the original 14 MVP files and adds domain services, dashboard/admin/practice routes, Flutter API/model/screen modules, and a deployment security checklist. The additional API routers are mounted by `backend/app/main.py`.

### Important deployment note
The current MVP still includes development identity/bootstrap and prototype moderation endpoints. Protect or replace them with university SSO, JWT/session handling, role-based authorization and human moderation before public deployment. See `docs/SECURITY.md`.

## Kino, videomateriallar va Student Practice Lab

BookCoin endi ta'limiy media katalogi va topshiriqlarni topshirish oqimini ham o'z ichiga oladi.

### Media API
- `GET /media` — faol kino, video, ma'ruza va hujjatli materiallar katalogi.
- `POST /media` — media material qo'shish (hozircha prototip; production'da admin roli bilan himoyalang).
- `POST /media/{media_id}/progress` — talabaning ko'rish progressini saqlash.
- `GET /media/progress/{user_id}` — talabaning media progressi.

`POST /media` namunasi:
```json
{"title":"Makroiqtisodiyotga kirish","description":"O'quv video","media_type":"lecture","category":"Economics","url":"https://example.com/video","duration_minutes":25}
```

### Practice API
- `GET /practice/catalogue` — bazadagi topshiriqlar katalogi (baza bo'sh bo'lsa demo katalog qaytadi).
- `POST /practice/tasks` — yangi topshiriq yaratish (admin himoyasi production'da shart).
- `POST /practice/tasks/{task_id}/submissions` — talaba javobini va dalil havolasini yuboradi.
- `GET /practice/submissions/{submission_id}` — topshirilgan ish holatini ko'rish.
- `POST /practice/submissions/{submission_id}/review` — moderator ishni tasdiqlaydi yoki rad etadi.

Tasdiqlangan amaliy topshiriq uchun server `CoinLedger`ga idempotency key bilan mukofot yozadi va portfolio yozuvini yaratadi. Media ko'rishning o'zi avtomatik coin bermaydi: coin faqat tekshirilgan amaliy natija yoki boshqa tasdiqlangan faoliyat uchun beriladi.

### Yo'nalishlar
Boshlang'ich namunaviy katalog: iqtisodiyot (budjet, bank krediti), filologiya (matn tahriri), IT (algoritm debugging). PracticeTask jadvaliga yangi topshiriqlar kiritib, huquq, psixologiya, tibbiyot, muhandislik, pedagogika va boshqa fakultetlarga kengaytirish mumkin.

### Muhim ishga tushirish eslatmasi
Mavjud MVP `Base.metadata.create_all()` ishlatadi. Yangi media/practice jadvallari yangi bo'sh bazada avtomatik yaratiladi. Avvaldan mavjud PostgreSQL bazasida esa `create_all` yangi jadvallarni qo'shadi, lekin mavjud ustunlarni migratsiya qilmaydi; production uchun Alembic migratsiyasi, autentifikatsiya va admin/moderator RBAC majburiy.
Flutter'dagi Learning Hub API katalogini ko'rsatadi. Haqiqiy video player, xavfsiz media hosting va talaba loginidan user ID olish keyingi integratsiya bosqichidir.

## Veb-interfeys: telefon va kompyuterda ishlatish

Backend endi o‘zi veb-interfeysni ham beradi (`backend/app/web/index.html`). Bitta manzil ham telefonda, ham kompyuterda ishlaydi, o‘rnatish talab qilinmaydi.

### Ishga tushirish (kompyuter)
```bash
./run_local.sh          # yoki Windows: python -m venv .venv && .venv\Scripts\pip install -r backend\requirements.txt && .venv\Scripts\uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000
```
- Kompyuterda: http://localhost:8000/app/
- Telefonda (bir xil Wi-Fi): skript chiqargan `http://<kompyuter-IP>:8000/app/` manzilini oching.
  Telefonning brauzerida “Bosh ekranga qo‘shish” tanlang, shunda ilova kabi ochiladi.
- Windows Defender 8000-portni so‘raganda “Ruxsat berish”ni tanlang.

### Docker bilan (PostgreSQL bilan)
```bash
cp .env.example .env && docker compose up --build
```
Keyin http://localhost:8000/app/ (yoki LAN IP orqali telefonda).

### Nima qilinadi
- Kirish (demo, parolsiz), bosh sahifa: balans, statistika, coin yechib olish so‘rovi.
- Kitoblar: o‘qishni boshlash, taqriz (kamida 100 belgi), 5 ta savol.
- Kino & video: materiallar ro‘yxati, ko‘rish progressi (coin bermaydi).
- Amaliyot: topshiriqlar, yechim yuborish, holatini ko‘rish.
- Boshqaruv (prototip): kitob/media qo‘shish, o‘qishni tasdiqlash, amaliy ishni baholash.

Ekran o‘lchamiga qarab moslashadi: telefonda pastki menyu, kompyuterda chap menyu. Qorong‘i rejim tizim sozlamasiga qarab yoqiladi.

### Muhim
Bu prototip. Production’dan oldin: universitet SSO, parol/sessiya, admin va moderator rollari (`/admin`, `/books` POST, `/media` POST, `/readings/{id}/approve`, `/practice/.../review`), `/dev/bootstrap-user` ni olib tashlash, migratsiyalar va testlar kerak.

### Flutter (`mobile/`)
Flutter ilovasi saqlab qo‘yilgan, lekin bu sessiyada Flutter SDK mavjud bo‘lmagani uchun kompilyatsiya qilinmagan. Telefon uchun veb-interfeys hozir to‘liq ishlaydi.

## Деплой на Render

1. Загрузите проект в GitHub-репозиторий (папка `.venv` и файл `bookcoin.db` в git не нужны, `.gitignore` их уже исключает).
2. На render.com: **New → Blueprint**, выберите репозиторий. Render прочитает `render.yaml` и создаст веб-сервис `bookcoin` и базу `bookcoin-db`.
3. Дождитесь окончания сборки. Адрес интерфейса: `https://<имя-сервиса>.onrender.com/app/`, API-документация: `/docs`.

Примечания:
- `DATABASE_URL` подставляется из базы автоматически; `SECRET_KEY` генерируется Render.
- Бесплатный веб-сервис засыпает без активности, первый запрос после паузы идёт медленно. Бесплатная база Render ограничена по времени, для реальных данных выберите платный план в `render.yaml` (`plan:`).
- Перед публичным запуском выполните пункты из `docs/SECURITY.md` (вход через SSO, роли, удаление `/dev/bootstrap-user`).
