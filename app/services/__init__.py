"""
Service exports for easy imports
"""
from app.services.user import (
    get_user_by_email, get_user_by_id, get_users,
    create_user, update_user, delete_user, authenticate_user
)
from app.services.filings import (
    get_filing_by_id, get_filing_by_accession, get_filings,
    create_filing, update_filing, delete_filing, fetch_latest_filings,
    download_filing_content, parse_form4_filing
)
from app.services.trades import (
    get_trade_by_id, get_trades, get_trade_details,
    create_trade, update_trade, delete_trade, get_sector_summary,
    process_filing_trades
)
from app.services.analytics import (
    get_analytics_dashboard, get_sector_analytics,
    get_company_analytics, get_insider_analytics,
    get_cache, set_cache
)
from app.services.notifications import (
    get_notification_by_id, get_notifications,
    create_notification, mark_notification_as_read, delete_notification,
    get_alert_settings, create_alert_settings, update_alert_settings,
    process_trade_notifications, send_email_notification
)
