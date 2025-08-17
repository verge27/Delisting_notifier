"""
Email functionality for the Delisting Notifier system.
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from configparser import ConfigParser
from utils import load_config

def send_email(body: str):
    """Send email notification with delisting report."""
    logger = logging.getLogger(__name__)
    
    try:
        config = load_config()
        email_conf = config['EMAIL']
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = '🔔 Daily Delisting Report'
        msg['From'] = email_conf['email_from']
        msg['To'] = email_conf['email_to']
        
        # Create both plain text and HTML versions
        text_part = MIMEText(body, 'plain')
        html_body = convert_markdown_to_html(body)
        html_part = MIMEText(html_body, 'html')
        
        msg.attach(text_part)
        msg.attach(html_part)
        
        # Send email
        with smtplib.SMTP(email_conf['smtp_server'], int(email_conf['smtp_port'])) as server:
            server.starttls()
            server.login(email_conf['email_from'], email_conf['email_password'])
            server.send_message(msg)
            
        logger.info("Email sent successfully")
        
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        raise

def convert_markdown_to_html(markdown_text: str) -> str:
    """Convert simple markdown formatting to HTML for email."""
    html = markdown_text
    
    # Convert headers
    html = html.replace('# ', '<h1>').replace('\n', '</h1>\n', 1) if '# ' in html else html
    html = html.replace('## ', '<h2>').replace('\n', '</h2>\n', 1) if '## ' in html else html
    html = html.replace('### ', '<h3>').replace('\n', '</h3>\n', 1) if '### ' in html else html
    
    # Convert bold text
    import re
    html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
    
    # Convert italic text
    html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
    
    # Convert line breaks
    html = html.replace('\n', '<br>\n')
    
    # Convert horizontal rules
    html = html.replace('---', '<hr>')
    
    # Add basic HTML structure
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Daily Delisting Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; }}
            h1, h2, h3 {{ color: #2c3e50; }}
            .alert {{ background-color: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; padding: 10px; border-radius: 5px; margin: 10px 0; }}
            .success {{ background-color: #d4edda; border: 1px solid #c3e6cb; color: #155724; padding: 10px; border-radius: 5px; margin: 10px 0; }}
            hr {{ border: none; border-top: 1px solid #eee; margin: 20px 0; }}
            .footer {{ font-size: 12px; color: #666; margin-top: 30px; border-top: 1px solid #eee; padding-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="{'alert' if '🚨' in html else 'success'}">
            {html}
        </div>
        <div class="footer">
            <p>This is an automated message from the Delisting Notifier system.</p>
        </div>
    </body>
    </html>
    """
    
    return html_template

def test_email_configuration():
    """Test email configuration by sending a test message."""
    try:
        test_body = """✅ **Email Configuration Test**

This is a test message from your Delisting Notifier system.

If you received this email, your email configuration is working correctly!

*Test sent at: """ + str(logging.getLogger(__name__).handlers[0].format(logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="", args=(), exc_info=None
        ))) + "*"
        
        send_email(test_body)
        print("✅ Test email sent successfully!")
        return True
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        return False

if __name__ == "__main__":
    # Test email functionality when run directly
    test_email_configuration()