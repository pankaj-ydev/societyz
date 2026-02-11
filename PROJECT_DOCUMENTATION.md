# 📌 Project Overview

**Project Name:** SocietyZ+
**Purpose:** A comprehensive Society Management System designed to handle resident management, visitor tracking, service requests, event scheduling, and room listings for a residential society.
**Type:** Web Application (Monolithic Django App)
**Tech Stack:**
- **Backend:** Python, Django 5.2.5
- **Database:** SQLite (Default)
- **Frontend:** HTML5, CSS3 (Bootstrap 5), JavaScript (Vanilla), AOS (Animate On Scroll)
- **Authentication:** Custom User Model (Mobile Number based)

---

# 📁 Folder Structure

```
SecurityZ+/
├── app/                        # Main Django Project Source
│   ├── app/                    # Project Configuration (Settings, URLs, WSGI)
│   ├── dev/                    # Development & Management Tools (Room Creation Scripts)
│   ├── media/                  # User Uploaded Files (Profile Pics, etc.)
│   ├── security/               # Placeholder App (Currently Empty)
│   ├── server/                 # Core Application Logic (Models, Views, URLs)
│   ├── static/                 # Static Assets (CSS, JS, Images)
│   ├── staticfiles/            # Collected Static Files for Production
│   ├── template/               # HTML Templates (Bootstrap based)
│   ├── db.sqlite3              # Database File
│   └── manage.py               # Django Management Script
```

---

# ⚙️ Backend Analysis

**Framework:** Django 5.2.5

### **Apps & Modules**
1.  **`app`**: Main configuration hub.
2.  **`server`**: The heart of the application. Handles all user interactions, database models, and logic.
3.  **`dev`**: Specialized admin tools, currently focused on bulk creation of room listings (`room_create_management_only`).
4.  **`security`**: initialized but currently unused (empty models/views).

### **Database Models (`server/models.py`)**
| Model | Description | Key Fields |
| :--- | :--- | :--- |
| **User** | Custom User Model | `mobile` (PK), `fullname`, `email` |
| **AdminProfile** | Administrator Roles | `UserLink`, `AdminCode`, `Role` (Super/Society/Staff) |
| **SocietyProfile** | Resident/Staff Profile | `UserLink`, `Code`, `Room_no`, `User_Category` (Resident/Staff/etc.), `Approval` |
| **Visitor** | Visitor Tracking | `visitor_name`, `visiting` (Person), `purpose`, `entry_time`, `exit_time`, `status` |
| **Notification** | Notices/Alerts | `posted_by`, `title`, `message`, `category_option` (Event/Security/etc.), `valid_until` |
| **RoomListing** | Property Management | `society`, `room_no`, `status` (Rent/Sold), `rent_price`, `sale_price` |
| **EventLog** | Event Scheduling | `title`, `date`, `start_time`, `location`, `is_mandatory` |
| **ServiceRequest** | Maintenance Tickets | `users`, `category` (Plumber/Electrician), `status`, `on_date` |
| **AdminUserProfileRequest**| User Approval Request | `U_Status`, `UserCode` |

### **Key Routes (`server/urls.py`)**
-   `/` -> Home
-   `/login/`, `/signup/` -> Authentication
-   `/dash/` -> User Dashboard
-   `/visitor/` -> Visitor Logs & Filters
-   `/event/` -> Event List
-   `/service-page/`, `/request-service/` -> Service Management
-   `/society/` -> Building/Room Status View
-   `/profile/` -> User Profile Management

### **Authentication System**
-   **Custom Login:** Uses `mobile` instead of username.
-   **Role-Based Access:** 
    -   **Admin:** Checks `AdminProfile`.
    -   **Resident/Staff:** Checks `SocietyProfile` status (`allowed`/`accepted`).
-   **Approvals:** New signups require admin approval (`Approval='pending'`).

---

# 🎨 Frontend Analysis

**UI Framework:** Bootstrap 5 (CDN), Boxicons, AOS Animation Library.
**Template Engine:** Django Templates (Jinja2-like).

### **Key Pages**
-   **`base.html`**: Master layout with Navbar and Footer info.
-   **`auth/`**: Login, Signup, Admin Signup, Profile Edit.
-   **`log/`**: Dashboard (`dash.html`), Visitor Log (`visitor.html`), Events (`event.html`), Services (`service.html`).
-   **`home/`**: Landing Page (`main.html`), Contact (`contact.html`), Building View (`build.html`).

### **Features**
-   **Responsive Design:** Mobile-friendly layouts via Bootstrap.
-   **Dynamic Filters:** Visitor logs have Today/Week/Month filters.
-   **Room Grid:** Visual representation of building occupancy (`build.html`).

---

# 🔄 Flow Explanation

**Example: Visitor Entry Flow**
1.  **User** (Guard/Admin) accesses `/visitor/` page.
2.  **View** (`VisitorUser_FunctionView`) fetches `Visitor` records linked to the logged-in user's building/room.
3.  **Template** (`visitor.html`) renders the list.
4.  **Action:** User filters by "Today".
5.  **View** receives POST request, calls `Visitor.objects.today()`, and refreshes the list in the response.

**Example: Service Request Flow**
1.  **User** selects "Plumber" on `/service-page/`.
2.  **Session** stores selection.
3.  **User** fills details on `/request-service/`.
4.  **View** (`request_service`) saves a new `ServiceRequest` model instance linked to `SocietyProfile`.
5.  **Redirect** back to status page.

---

# ✅ Already Implemented Features

-   [x] **Custom Authentication** (Mobile/Password)
-   [x] **Admin Dashboard** & Approval System
-   [x] **Resident Management** (Profile, Address, Family Members)
-   [x] **Visitor Tracking** (Entry/Exit timestamps, Purpose)
-   [x] **Event Management** (Create, View, Filter Past/Future)
-   [x] **Service Requests** (Book Plumber/Electrician, Track Status)
-   [x] **Building Management** (Visual Grid of Rooms A/B/C Blocks)
-   [x] **Notifications/Notice Board**
-   [x] **Room Listing** (Rent/Sell metadata)

---

# ❌ Missing Features / Incomplete Parts

-   **Security App:** The `security` app is created but completely empty.
-   **Password Reset:** No "Forgot Password" functionality found.
-   **Input Validation:**
    -   Mobile number format validation is basic.
    -   No strong password enforcement policy visible in custom views (relies on basic check).
-   **API:** No REST API (DRF) implemented; strictly server-side rendering.
-   **Tests:** `tests.py` files are empty across all apps.
-   **Error Handling:** Custom 404/500 pages validation is minimal (`ErrorMessage` view exists but generic).

---

# 🐞 Issues / Code Smells

1.  **Security Risk (Critical):**
    -   **Hardcoded Email Credentials** in `settings.py`.
    -   **Hardcoded Admin Key** (`SOCIETYZ_ADMIN_2026`) in `views.py`.
    -   `DEBUG = True` and `ALLOWED_HOSTS = ['*']` are unsafe for production.
2.  **Performance:**
    -   `datetime.now().year` is used as a default value in `models.py`. This is evaluated **once at server start**, not every time a record is saved. (Fixed in some `save` methods, but bad practice in field definition).
3.  **Code Structure:**
    -   `signup.py` logic (imported in views) logic is tightly coupled.
    -   Fat `views.py`: Much of the business logic (filtering, validation) resides directly in view functions.
4.  **Naming Conventions:**
    -   Mixed casing in variable names: `UserLink`, `AdminCode`, `recived` (typo: received).

---

# 🚀 Suggested Improvements

1.  **Environment Variables:** Move `SECRET_KEY`, Email Password, and Database configs to a `.env` file (using `python-dotenv`).
2.  **Fix Default Date:** Change `default=datetime.now().year` to a callable or handle strictly in `save()`.
3.  **Refactor Views:** Move complex logic (like Visitor filtering) to Model Managers or Service definitions.
    -   *Example:* The `VisitorQuerySet` is a good start, extend this pattern.
4.  **Upgrade to CBVs:** Class-Based Views (CBVs) would clean up the large function-based views in `server/views.py`.
5.  **REST API:** Implement Django Rest Framework (DRF) to support a future mobile app.
6.  **Pagination:** Add pagination to Visitor logs and Notification lists (currently loads all).

---

# 🛠 Possible Future Features

1.  **Payment Gateway:** Integration for Maintenance Bill payments.
2.  **Gatekeeper App:** Dedicated mobile view for security guards to quickly log entries.
3.  **Chat System:** Direct chat between Residents and Admin/Guard.
4.  **Parcel Management:** OTP-based parcel collecting system.
5.  **Vehicle Management:** Parking slot allocation and vehicle decal tracking.

---

# 📦 Dependencies

*Inferred from code (no `requirements.txt` found):*
-   `Django==5.2.5`
-   `Pillow` (Likely, for `ImageField`)
-   `asgiref`
-   `sqlparse`
-   `tzdata` (Windows support)

---

# ▶ How To Run Project

1.  **Install Python** (3.10+ recommended).
2.  **Install Dependencies:**
    ```bash
    pip install django pillow
    ```
3.  **Apply Migrations:**
    ```bash
    cd app
    python manage.py makemigrations
    python manage.py migrate
    ```
4.  **Create Superuser (Optional):**
    ```bash
    python manage.py createsuperuser
    ```
5.  **Run Server:**
    ```bash
    python manage.py runserver
    ```
6.  **Access App:** Open browser at `http://127.0.0.1:8000/`.

---

# 📚 Summary

**SocietyZ+** is a robust functional prototype for society management. It covers the core pillars of resident, visitor, and service management well. The database schema is comprehensive, though the codebase requires refactoring for security and scalability before a production launch. The UI is modern and responsive, making it a solid foundation for a commercial SaaS product.
