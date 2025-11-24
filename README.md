# Referral Management System

A web-based referral and tier-based reward management system that allows former students to refer new candidates to courses and receive rewards based on referrals and conversions.

## Features

- **User Authentication**: Secure login system with session management
- **Referral Management**: Add referrals via form or CSV upload
- **Points System**: 50 points per referral, 250+ points for conversions
- **Tier System**: Bronze, Silver, Gold, Diamond tiers with benefits
- **Admin Panel**: Complete user and referral management
- **Reporting**: Downloadable CSV reports (weekly, monthly, all-time)
- **Audit Logging**: Complete activity tracking

## Installation

1. **Clone or extract the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   cd backend
   python app.py
   ```

4. **Access the application**:
   Open your web browser and go to `http://localhost:5000`

## Login Credentials

### Admin Access
- **Username**: `admin`
- **Password**: `admin123`

### Demo User
- **Username**: `demo_user`
- **Password**: `Password123`

## Usage

### For Users (Referrers)
1. **Login** with your credentials
2. **View Dashboard** to see your points, tier, and referrals
3. **Add Referrals**:
   - Use the "Add Referral" tab to add individual referrals
   - Use the "CSV Upload" tab to bulk upload referrals
4. **Track Progress** in the "My Referrals" tab

### For Administrators
1. **Login** with admin credentials
2. **Manage Users**: Create, edit, delete users and reset passwords
3. **Manage Referrals**: Update referral status and mark conversions
4. **Generate Reports**: Download CSV reports for different time periods
5. **View Logs**: Monitor system activity

## CSV Upload Format

When uploading referrals via CSV, use this format:

```csv
name,phone,city,relationship,qualification,course_interested,email
John Doe,1234567890,New York,Friend,Graduate,Web Development,john@example.com
Jane Smith,9876543210,Los Angeles,Colleague,MBA,Data Science,
```

**Required columns**: name, phone, city, relationship, qualification, course_interested  
**Optional columns**: email

## Tier System

| Tier | Points Needed | Free Courses | Product Discount | Referral Bonus |
|------|---------------|--------------|------------------|----------------|
| Bronze | 0 | None | 0% | 5% |
| Silver | 10,000 | 1 | 2% | 5% |
| Gold | 25,000 | 2 | 4% | 6% |
| Diamond | 50,000 | All | 6% | 10% |

## Points System

- **50 points** for each referral submission
- **250 points** for each conversion (when admin marks as "Converted")
- **Additional 1%** of admission amount for conversions
- Admin can manually adjust points for users

## File Structure

```
ReferralManagement/
├── backend/
│   └── app.py              # Main Flask application
├── data/
│   ├── users.json          # User data storage
│   ├── referrals.json      # Referral data storage
│   └── logs.json           # Activity logs
├── templates/
│   ├── login.html          # Login page
│   ├── user_dashboard.html # User dashboard
│   └── admin_dashboard.html # Admin panel
├── static/
│   ├── css/
│   │   └── style.css       # Application styles
│   └── js/
│       ├── user_dashboard.js    # User dashboard functionality
│       └── admin_dashboard.js   # Admin panel functionality
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Security Features

- Session-based authentication with 15-minute timeout
- Password validation (8+ characters, uppercase, alphanumeric)
- Duplicate referral prevention
- Admin-only access controls
- Activity logging and audit trail

## Technical Specifications

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Data Storage**: JSON files (no database required)
- **Session Management**: Flask sessions with timeout
- **File Upload**: CSV processing with validation
- **Responsive Design**: Mobile-friendly interface

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port in `app.py` (line 501): `app.run(debug=True, port=5001)`
2. **File permission errors**: Ensure the application has write access to the `data/` directory
3. **CSV upload errors**: Check that your CSV file matches the required format exactly

### Error Messages

- **"Invalid credentials"**: Check username and password
- **"Duplicate referral found"**: Referral with same name/phone/email already exists
- **"Password must be 8+ characters..."**: Password doesn't meet security requirements

## Contributing

This system is designed to be easily customizable. You can:
- Modify tier requirements and benefits
- Add new fields to referral forms
- Customize the user interface
- Add new report types
- Integrate with external systems

## Support

For issues or questions about this referral management system, please check the troubleshooting section above or review the application logs in the `data/logs.json` file for detailed error information.