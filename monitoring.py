import logging
import time

class SystemMonitor:
    """
    Monitors system health and logs performance metrics.
    """
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def check_system_status(self):
        """Check system health status."""
        # In a real app, this might check DB connection, disk space, etc.
        return {'healthy': True, 'message': 'System is running normally'}

    def record_login(self, username, success):
        """Record a login attempt."""
        status = "Success" if success else "Failure"
        self.logger.info(f"Login attempt by {username}: {status}")

    def record_transaction(self, duration):
        """Record transaction processing time."""
        self.logger.info(f"Transaction processed in {duration:.2f} seconds")

    def record_error(self):
        """Increment error counter or log error."""
        self.logger.error("System error recorded")
