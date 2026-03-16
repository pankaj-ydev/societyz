# 🏙️ SocietyZ+ | Society Management System

**SocietyZ+** is a professional, monolithic web application built with **Django** to streamline the day-to-day operations of residential societies. It provides a robust set of tools for resident management, visitor tracking, automated service requests, and administrative oversight.

---

## 🛠️ Tech Stack

### **Backend**
- **Core Framework:** Python 3.10+ & Django 5.2.5
- **Database:** SQLite (Persistent storage for accounts, logs, and listings)
- **Authentication:** Custom User model using **Mobile Number** as the primary identity.
- **Security:** CSRF Protection, Role-Based Access Control (RBAC), and custom security decorators.

### **Frontend**
- **Template Engine:** Django Templates (Server-Side Rendering)
- **Styling:** Bootstrap 5 (Responsive UI)
- **Icons:** Bootstrap Icons, Boxicons, FontAwesome
- **Animations:** AOS (Animate On Scroll) for a premium feel.
- **Logic:** Vanilla JavaScript for dynamic filtering and modal interactions.

---

## 🏗️ Technical Architecture

### **Custom User Model**
The project implements a custom `User` model (`AbstractBaseUser`) where the **Mobile Number** is the unique identifier for login, replacing the standard Django username.

### **Role-Based Access Control (RBAC)**
Access is strictly managed via two primary custom decorators:
1.  **`@admin_only`**: Grants access only to users with `is_staff` or `is_superuser` flags. Used for the Admin Dashboard, Error Logs, and Contact Enquiries.
2.  **`@society_user_only`**: Grants access to residents and service providers while explicitly blocking administrative users from regular user pages to maintain role separation.

### **Middlewares & Logic**
- **`ErrorLoggingMiddleware`**: Automatically captures and logs all 500 server errors into a database for administrative review.
- **`get_user_information` (Context Processor)**: Injects real-time user profile data (like name, room number, and role) into every template for consistent navigation displays.

---

## 📊 Database Models

| Model | Purpose | Key Attributes |
| :--- | :--- | :--- |
| **User** | Core identity | `mobile`, `fullname`, `email`, `referral_code` |
| **SocietyProfile** | Resident/Staff data | `Room_no`, `User_Category`, `Approval`, `Code` |
| **Visitor** | Security tracking | `visitor_name`, `purpose`, `entry_time`, `exit_time`, `status` |
| **Notification** | Communication | `title`, `message`, `target_user`, `category_option` |
| **ServiceRequest** | Maintenance | `category` (AC/Plumber/etc.), `status`, `ServiceStar` |
| **RoomListing** | Property status | `room_no`, `status` (Rent/Sold), `rent_price`, `area_sqft` |
| **EventLog** | Social planning | `title`, `date`, `start_time`, `location`, `is_mandatory` |
| **AdminUserProfileRequest** | Approval routing | `UserCode`, `Recived` (Admin or Room Head) |
| **ContactEnquiry** | Public inquiries | `full_name`, `email`, `subject`, `message` |
| **ErrorLog** | System health | `url`, `error_message`, `traceback`, `created_at` |

---

## 🚀 Key Features by Role

### **🏠 For Residents & Household Heads**
-   **Dashboard:** High-level view of today's visitors, events, and pending room requests.
-   **Household Approval:** The first resident of a room acts as the **Head**. They receive and approve/reject registration requests from subsequent family members/roommates.
-   **Smart Notifications:** A personal notification center showing society-wide news or private messages.
-   **Service Booking:** Raise requests for AC repair, plumbing, or cleaning and track their status in real-time.
-   **Visitor Log:** View historical logs of people who visited their specific room.

### **🛡️ For Administrators**
-   **Admin Dashboard:** Oversight of all society activities.
-   **Resident Management:** Approve new room heads and manage existing profiles.
-   **Notification Center:** Send targeted notifications to specific users or broadcast society-wide alerts.
-   **Enquiry Management:** A dedicated interface for viewing and managing public contact form submissions.
-   **System Logs:** Advanced dashboard to track server errors and tracebacks for debugging.

---

## 🔎 Page & Path Analysis

### **Public Pages**
-   `/` : The landing page showcasing society amenities.
-   `/login/` / `/signup/` : Custom mobile-based authentication portal.
-   `/admin/signup/` : Dedicated portal for staff registration.
-   `/contact/` : Public enquiry form.

### **User Portal (`/in/`)**
-   `/dash/` : The nerve center for the logged-in resident.
-   `/notification/` : Unified inbox for approvals and notices.
-   `/visitor/` : Searchable and filterable visitor history.
-   `/society/` : Visual grid representing building status (A/B/C Blocks).
-   `/profile/` : Management of personal details and profile images.

### **Admin Portal (`/in/admin-dashboard/`)**
-   `/admin/users/` : Overview of all registered users.
-   `/admin/approvals/` : Queue for pending Room Head registrations.
-   `/admin/notifications/` : History management for all sent messages.
-   `/admin/contacts/` : Full list of external enquiries.
-   `/admin/error-logs/` : Technical system health monitor.

---

## 🛠️ Management & Installation

### **Installation**
1.  **Clone the repository** and navigate to the root directory.
2.  **Initialize Environment:**
    ```bash
    python -m venv env
    source env/bin/activate  # env\Scripts\activate on Windows
    ```
3.  **Install Dependencies:**
    ```bash
    pip install django pillow
    ```
4.  **Database Setup:**
    ```bash
    cd app
    python manage.py makemigrations
    python manage.py migrate
    ```

### **Running the Application**
```bash
python manage.py runserver
```
The application will be accessible at `http://localhost:8000`.

---

## 🛡️ Security Note
The system uses a **Household Isolation** policy. Requests for new members are automatically routed to the existing Room Head, ensuring that the primary resident has control over who is allowed in their home. Admin oversight is maintained for the primary room registration to ensure building-wide security.
