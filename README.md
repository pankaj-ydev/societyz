# 🏢 Society Management System

The **Society Management System** is a full-featured web application built using **Django, Python, Bootstrap, and SQLite**.  
It is designed to simplify residential society operations such as member access, visitor logs, billing, event management, and notifications.

---

## 🔑 Features

- 👤 **Resident Login with Room Number**  
  - First registered user of a room = Room Admin  
  - Admin can grant/revoke access for co-residents  

- 🚪 **Access Control**  
  - Only residents with room number can log in  
  - Non-residents need reference approval  
  - Outsiders (non-residents) can only view public events/notifications  

- 📋 **Visitor Log**  
  - Personal visitor tracking with filters (by name, last 1 week/month)  
  - Data securely stored without exposing routes  

- 💸 **Payment Management**  
  - Dashboard showing pending/paid bills  
  - Auto bill generation on the 5th of every month  
  - Late payments tracked by the system  

- 📢 **Notification System**  
  - Urgent alerts and updates displayed in the dashboard  

- 🎉 **Events & Functions**  
  - Residents can upload event images/videos (Instagram-style feed)  
  - View-only system: no likes, comments, or follows  

- 🏠 **Room & Property Management**  
  - Track room ownership: Buy, Resell, or Sold status  
  - Complete details available inside dashboard  

---

## 💻 Tech Stack

- **Frontend:** HTML, CSS, Bootstrap  
- **Backend:** Django, Python  
- **Database:** SQLite  
- **Authentication:** Room-based access with role management  

---

## 🚧 Project Status

**In Development** 🛠️  
Upcoming enhancements:  
- Online payment gateway  
- PDF bill downloads  
- SMS/Email notification system  

---

## 📂 Repository

[👉 Society Management System (GitHub Repo)](https://github.com/sureshdulupolai/SocietyZ)
