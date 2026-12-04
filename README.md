# 🚗 Uber Ride Analysis – Data Analytics & Business Intelligence
**Round 5 | 2026**

An end-to-end data analytics project analyzing **150,000 Uber ride bookings from 2024** using Python, SQL Server, Tableau, and Power BI. The project focuses on transforming raw booking data into meaningful business insights through data preprocessing, statistical analysis, relational database development, and interactive dashboards.

---

## 📌 Project Overview

The project aims to understand Uber's ride-booking performance, identify factors affecting successful bookings, analyze cancellation patterns, and evaluate operational efficiency.

Starting with raw booking data, we perform data cleaning and validation, organize the data into a relational database using a Star Schema, conduct exploratory and statistical analysis, and develop business intelligence dashboards to communicate findings and support data-driven decision-making.

### Project Details

| Attribute | Description |
|---|---|
| Project Name | Uber Ride Analysis |
| Dataset | Uber Ride Bookings (2024) |
| Data Source | Kaggle |
| Records | 150,000 bookings |
| Original Features | 21 columns |
| Main Identifier | Booking ID |
| Domain | Transportation & Mobility Analytics |

---

## 🎯 Project Objectives

- **Booking Performance:** Analyze booking statuses and identify the factors influencing successful and unsuccessful rides.
- **Revenue Analysis:** Explore booking values, revenue distribution, and vehicle-type performance.
- **Cancellation Analysis:** Investigate cancellation patterns, reasons, and operational factors contributing to unsuccessful bookings.
- **Operational Efficiency:** Examine customer demand, waiting times, peak hours, and location-based performance.
- **Business Intelligence:** Develop interactive dashboards to communicate findings and support business decisions.

---

## 📊 Dataset Description

The dataset contains 150,000 Uber ride-booking records from 2024, covering customer information, booking statuses, vehicle types, payment methods, trip distances, and operational performance.

### Measures

- Booking Count
- Booking Value
- Ride Distance
- Average VTAT (Vehicle Time to Arrive at pickup)
- Average CTAT (Customer Time to Arrive at destination)
- Driver Rating
- Customer Rating

### Dimensions

- Customer
- Booking Status
- Vehicle Type
- Location
- Payment Method
- Booking Reasons
- Date
- Time

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|---|---|
| Python | Data preprocessing, cleaning, EDA, statistical analysis, and visualization |
| Pandas & NumPy | Data manipulation and numerical operations |
| Matplotlib & Seaborn | Exploratory data visualization |
| SQL Server | Database development, data organization, and business queries |
| Tableau | Interactive dashboards and business intelligence |
| Power BI | Business intelligence and data visualization |

---

## 🔄 Project Workflow

The project follows an end-to-end data analytics workflow consisting of seven main phases.

| Phase | Activities | Tools |
|---|---|---|
| 1. Data Loading | Import raw CSV data for investigation and database development | Python, SQL Server |
| 2. Data Preprocessing & Cleaning | Combine Date and Time, standardize IDs, convert data types, and handle missing values | Python, SQL Server |
| 3. Data Validation | Investigate missing values, duplicates, ID consistency, numerical ranges, and formatting | Python, SQL Server |
| 4. Database Development | Design and implement a Star Schema with one Fact Table and eight Dimension Tables | SQL Server |
| 5. Statistical Analysis & EDA | Perform descriptive and inferential statistics, exploratory analysis, and visualization | Python |
| 6. Dashboard Development | Build dashboards covering booking performance, cancellations, customer experience, pricing, vehicle performance, and time trends | Tableau, Power BI |
| 7. Insights & Recommendations | Extract business insights and develop actionable recommendations | Python, SQL Server, Tableau, Power BI |

---

## 🗄️ Database Design

To improve data organization and support efficient analysis, the original flat dataset was transformed into a relational database using a **Star Schema**.

The database consists of:

- One central Fact Table containing booking-related measures and foreign keys.
- Eight Dimension Tables providing descriptive information about bookings and their related attributes.

This structure supports organized data management, analytical queries, and business intelligence reporting.

---

## 📈 Key Performance Indicators (KPIs)

The analysis produced the following key performance indicators:

| Category | KPI | Result |
|---|---|---:|
| Volume | Total Bookings | 150,000 |
| Success | Completed Rides | 93,000 |
| Success | Completion Rate | 62% |
| Revenue | Booking Value from Completed Rides | 47.26M |
| Revenue | Average Booking Value | 508.30 |
| Vehicles | Highest Completed-Ride Booking Value (Auto) | 11.73M |
| Vehicles | Highest Total Ride Distance (Auto) | 625,616 km |
| Cancellations | Driver-Related Cancellations | 27,000 (18%) |
| Cancellations | No Driver Found | 7% |
| Cancellations | Customer Cancellations | 7% |
| Cancellations | Incomplete Rides | 6% |
| Time | Busiest Hour | 6 PM (12,397 bookings) |
| Location | Highest Cancellation Rate (Vinobapuri, 100+ bookings) | 29.65% |
| Waiting Time | Average VTAT for Customer-Cancelled Rides | 12.51 min |
| Waiting Time | Overall Average VTAT | 8.46 min |

---

## 💡 Key Business Insights

### 1. Booking Performance

- Out of 150,000 bookings, 93,000 were successfully completed, representing a 62% completion rate.
- Driver cancellations represent the largest unsuccessful booking category, accounting for 18% of all bookings.
- No Driver Found and customer cancellations each account for 7%, while incomplete rides represent 6%.

### 2. Revenue & Vehicle Performance

- Completed rides generated approximately 47.26M in booking value.
- Auto recorded the highest completed-ride booking value, contributing approximately 11.73M.
- Auto also recorded the highest total ride distance, reaching 625,616 km.
- Average booking value varies only slightly across vehicle types.

### 3. Cancellation Behavior

- Wrong Address is the most frequent customer cancellation reason, with 2,362 cases.
- Customer Related Issue is the most frequent driver cancellation reason, with 6,837 cases.
- Vinobapuri recorded the highest cancellation rate (29.65%) among pickup locations with at least 100 bookings.

### 4. Operational Efficiency & Customer Experience

- 6 PM is the busiest hour, recording 12,397 bookings.
- Booking demand is relatively consistent across weekdays, with Monday recording the highest number of bookings.
- Customer-cancelled rides have a higher average VTAT of 12.51 minutes compared with the overall average of 8.46 minutes, suggesting a potential relationship between waiting time and customer cancellations.

### Main Finding

**Driver-related cancellations are the largest source of unsuccessful bookings**, highlighting the importance of improving driver availability, allocation, and operational performance.

---

## 🎯 Business Recommendations

Based on the findings, the following recommendations were proposed:

| # | Recommendation | Proposed Action |
|---|---|---|
| 1 | Improve Driver Availability | Optimize driver allocation and monitor driver-related cancellation patterns. |
| 2 | Improve Pickup Information | Enhance pickup location accuracy and customer-driver communication to reduce wrong-address cancellations. |
| 3 | Optimize Peak-Hour Operations | Increase driver availability and monitor demand during peak hours, especially between 5 PM and 7 PM. |
| 4 | Focus on High-Cancellation Locations | Investigate cancellation patterns in Vinobapuri and Akshardham and improve pickup operations. |
| 5 | Optimize Vehicle Allocation | Use demand and booking-value trends by vehicle type to improve vehicle distribution, particularly for Auto. |
| 6 | Reduce Waiting Time | Monitor VTAT and improve driver response and arrival times to reduce waiting-related cancellations. |

---

## 📊 Dashboards

The project includes interactive business intelligence dashboards designed to explore different aspects of Uber's booking performance.

### Tableau

The Tableau dashboards cover:

- **Overview Dashboard:** Booking KPIs, booking demand, revenue, and overall performance.
- **Booking Success Analysis:** Completion rates, vehicle performance, and success patterns across different time periods.
- **Cancellation Analysis:** Cancellation trends, reasons, and location-based performance.
- **Experience & Pricing Analysis:** Customer experience, ratings, waiting times, and booking values.

### Power BI

Additional business intelligence dashboards are developed to provide interactive reporting and further explore the project's analytical findings.

---

## 👥 Team Members & Responsibilities

**Instructor:** Dr. Amal Mahmoud

| Team Member | Role | Responsibilities |
|---|---|---|
| Alaa Mohammad Taher | Team Leader | Python preprocessing, cleaning, descriptive statistics in python, Tableau Overview Dashboard, and Booking Success Analysis Dashboard |
| Mennatullah Mohammad Ahmad | Team Member | Inferential statistics, EDA, insights in python, and Experience & Pricing Dashboard in tableau |
| David Emil | Team Member | Data preprocessing in SQL, insights, and dashboard development in powerbi |
| Zeyad Mohammad | Team Member | SQL insights queries, insights, and dashboard development in powerbi |
| Alhassan Mohammad | Team Member | SQL database schema development (Star Schema) and Cancellation Analysis Dashboard in tableau |

---

## 📁 Project Files

The repository contains the project materials including:
Python,
SQL,
Tableau,
PowerBi, and
Streamlit files

- Data Source : https://www.kaggle.com/datasets/yashdevladdha/uber-ride-analytics-dashboard
- Drive link contains all project files : https://drive.google.com/drive/folders/1lqxKXeR_dr_S-0P7bqzfnaKATpC60KJ7?usp=sharing

---
## Project Repository Structure

Uber-Ride-Analysis/
│
├── Python/
│   └── Uber_Rides_Proj_Visuals...
│
├── SQL/
│   ├── Diagram.png
│   └── UberNCR_Full_Project_2...
│
├── Tableau/
│   └── Final_Version_Uberproj.t...
│
├── PowerBI/
│   └── Uber.pbip
│
├── Streamlit/
│   └── app.py
│
├── Presentation/
│   └── Uber Ride Analysis.pptx
│
└── README.md


## 🚀 Project Outcome

This project demonstrates an end-to-end data analytics workflow, from raw data investigation and preprocessing to database development, statistical analysis, and interactive business intelligence dashboards.

By combining Python, SQL Server, Tableau, and Power BI, the project transforms 150,000 Uber ride bookings into actionable insights that help identify operational challenges, understand customer behavior, evaluate vehicle performance, and support data-driven business decisions.

---

**Project:** Uber Ride Analysis – Round 5 (2026)  
**Track:** Professional Data Analytics 
**Tools:** Python | SQL Server | Tableau | Power BI
