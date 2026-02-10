"""
Email service for sending OTPs via Gmail SMTP.
"""

import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional


def send_otp_email(email: str, otp: str, name: Optional[str] = None) -> bool:
    """
    Send OTP email to user via Gmail SMTP.
    Returns True if sent successfully.
    """
    
    # Get configuration from environment
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    from_email = os.getenv("FROM_EMAIL", smtp_user)
    from_name = os.getenv("FROM_NAME", "Domain Chatbot")
    
    # Validate configuration
    if not all([smtp_user, smtp_pass]):
        print("⚠️  Email configuration missing! Check your .env file.")
        print("Falling back to console output...")
        return _send_console_email(email, otp, name)
    
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = "Your Login Code - Domain Chatbot"
        msg['From'] = f"{from_name} <{from_email}>"
        msg['To'] = email
        
        # Plain text version
        text_body = f"""
Hi {name or 'there'},

Your login code for Domain Chatbot is: {otp}

This code will expire in 10 minutes.

If you didn't request this code, you can safely ignore this email.

Best regards,
Domain Chatbot Team
        """.strip()
        
        # HTML version (better looking)
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Your Login Code</title>
            <style>
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    line-height: 1.6; 
                    color: #333; 
                    margin: 0;
                    padding: 0;
                    background-color: #f4f4f4;
                }}
                .container {{ 
                    max-width: 600px; 
                    margin: 20px auto; 
                    background: white;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }}
                .header {{ 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    color: white; 
                    padding: 30px; 
                    text-align: center; 
                }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .content {{ padding: 40px 30px; }}
                .otp-container {{
                    background: #f8f9fa;
                    border-radius: 8px;
                    padding: 20px;
                    margin: 25px 0;
                    text-align: center;
                    border-left: 4px solid #667eea;
                }}
                .otp-code {{ 
                    font-size: 36px; 
                    font-weight: bold; 
                    color: #667eea; 
                    letter-spacing: 8px;
                    margin: 10px 0;
                }}
                .warning {{
                    background: #fff3cd;
                    border: 1px solid #ffeaa7;
                    color: #856404;
                    padding: 15px;
                    border-radius: 5px;
                    margin-top: 20px;
                    font-size: 14px;
                }}
                .footer {{ 
                    background: #f8f9fa; 
                    padding: 20px; 
                    text-align: center; 
                    color: #6c757d;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔐 Domain Chatbot</h1>
                    <p>Secure Login Code</p>
                </div>
                <div class="content">
                    <h2>Hi {name or 'there'},</h2>
                    <p>You requested to log in to your Domain Chatbot account.</p>
                    
                    <div class="otp-container">
                        <p style="margin: 0 0 10px 0; color: #666;">Your login code is:</p>
                        <div class="otp-code">{otp}</div>
                        <p style="margin: 10px 0 0 0; color: #666; font-size: 14px;">Valid for 10 minutes</p>
                    </div>
                    
                    <p>Enter this code on the login page to access your account.</p>
                    
                    <div class="warning">
                        <strong>⚠️ Security Notice:</strong><br>
                        If you didn't request this code, please ignore this email. Someone may have entered your email address by mistake.
                    </div>
                </div>
                <div class="footer">
                    <p>This is an automated message from Domain Chatbot.</p>
                    <p>© 2024 Domain Chatbot. All rights reserved.</p>
                    <p style="margin-top: 10px; font-size: 11px;">
                        Need help? Contact us at support@domainchatbot.com
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Attach both versions
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        # Connect to Gmail SMTP
        context = ssl.create_default_context()
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls(context=context)  # Secure the connection
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        
        print(f"✅ Email sent successfully to {email}")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Gmail authentication failed: {e}")
        print("Check your SMTP_USER and SMTP_PASS in .env file")
        print("Make sure you're using an App Password, not your regular Gmail password")
        return _send_console_email(email, otp, name)
        
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
        print("Falling back to console output...")
        return _send_console_email(email, otp, name)


def _send_console_email(email: str, otp: str, name: Optional[str] = None) -> bool:
    """
    Fallback: Print email to console (for development).
    """
    print("\n" + "="*60)
    print("📧 EMAIL (Console Fallback - Check .env configuration)")
    print("="*60)
    print(f"To: {email}")
    print(f"Subject: Your Login Code - Domain Chatbot")
    print(f"\nBody:")
    print(f"Hi {name or 'there'},")
    print(f"\nYour login code is: {otp}")
    print(f"This code expires in 10 minutes.")
    print("="*60 + "\n")
    return True