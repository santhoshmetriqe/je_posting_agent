import os
from dotenv import load_dotenv
from je_agent import JEAgent
from database import DatabaseManager

def main():
    # Load environment variables
    load_dotenv()
    
    # Configuration
    RPA_ENDPOINT = os.getenv('RPA_ENDPOINT')
    CHECK_INTERVAL = 30  # seconds
    
    # Initialize components
    db_manager = DatabaseManager()
    
    with db_manager.get_connection() as conn:
        je_agent = JEAgent(RPA_ENDPOINT, conn, CHECK_INTERVAL)
        
        # Sample reconciled data from BR process
        reconciled_data = [
            {"id": "JE001", "amount": 1500.00, "account": "1001"},
            {"id": "JE002", "amount": -750.50, "account": "2001"}
        ]
        
        # Process entries
        processed_entries = je_agent.process_reconciled_data(reconciled_data)
        
        print(f"Processed {len(processed_entries)} journal entries")

if __name__ == "__main__":
    main()