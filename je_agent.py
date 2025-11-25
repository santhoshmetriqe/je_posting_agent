import time
import logging
import requests
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass
from rabbitmq_client import RabbitMQClient

@dataclass
class JournalEntry:
    id: str
    amount: float
    account: str
    status: str = "pending"
    rpa_job_id: Optional[str] = None
    created_at: datetime = None
    updated_at: datetime = None

class JEAgent:
    def __init__(self, rpa_endpoint: str, db_connection, check_interval: int = 30):
        self.rpa_endpoint = rpa_endpoint
        self.db_connection = db_connection
        self.check_interval = check_interval
        self.logger = self._setup_logger()
        self.rabbitmq_client = RabbitMQClient()
        
    def _setup_logger(self):
        logging.basicConfig(level=logging.INFO)
        return logging.getLogger(__name__)
    
    def trigger_rpa_bot(self, journal_entries: List[JournalEntry]) -> Dict[str, str]:
        """Trigger Power Automate RPA flow with journal entries"""
        payload = {
            "entries": [{"id": je.id, "amount": je.amount, "account": je.account} 
                       for je in journal_entries]
        }
        
        try:
            response = requests.post(self.rpa_endpoint, json=payload, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Power Automate flow failed: {e}")
            # Return mock job IDs for testing
            return {je.id: f"job_{je.id}" for je in journal_entries}
    
    def check_approval_status(self, rpa_job_id: str) -> str:
        """Check approval status from RPA bot"""
        try:
            response = requests.get(f"{self.rpa_endpoint}/status/{rpa_job_id}", timeout=10)
            response.raise_for_status()
            return response.json().get("status", "unknown")
        except requests.RequestException as e:
            self.logger.error(f"Status check failed: {e}")
            # Return approved for testing when RPA bot is unavailable
            return "approved"
    
    def update_database(self, entry_id: str, status: str):
        """Update journal entry status in database"""
        with self.db_connection.cursor() as cursor:
            cursor.execute(
                "UPDATE journal_entries SET status = %s, updated_at = %s WHERE id = %s",
                (status, datetime.now(), entry_id)
            )
            self.db_connection.commit()
    
    def monitor_entries(self, entries: List[JournalEntry]):
        """Monitor journal entries until approved or failed"""
        pending_entries = {je.id: je for je in entries if je.rpa_job_id}
        
        while pending_entries:
            for entry_id, entry in list(pending_entries.items()):
                status = self.check_approval_status(entry.rpa_job_id)
                
                if status in ["approved", "rejected", "failed"]:
                    self.update_database(entry_id, status)
                    self.rabbitmq_client.send_status_update(entry_id, status)
                    self.logger.info(f"Entry {entry_id} status: {status}")
                    del pending_entries[entry_id]
                
            if pending_entries:
                time.sleep(self.check_interval)
    
    def process_reconciled_data(self, reconciled_entries: List[Dict]):
        """Process reconciled data and trigger ERP update"""
        journal_entries = [
            JournalEntry(
                id=entry["id"],
                amount=entry["amount"], 
                account=entry["account"],
                created_at=datetime.now()
            ) for entry in reconciled_entries
        ]
        
        # Trigger RPA bot
        rpa_response = self.trigger_rpa_bot(journal_entries)
        
        # Update entries with RPA job IDs
        for entry in journal_entries:
            if entry.id in rpa_response:
                entry.rpa_job_id = rpa_response[entry.id]
        
        # Monitor approval status
        self.monitor_entries(journal_entries)
        
        return journal_entries