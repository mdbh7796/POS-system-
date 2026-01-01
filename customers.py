class CustomerManager:
    """
    Manages customer data and loyalty program.
    """
    def __init__(self, db):
        self.db = db

    def get_customer(self, customer_id):
        """Get customer details."""
        return self.db.get_customer(customer_id)

    def search_customers(self, query):
        """Search for customers."""
        return self.db.search_customers(query)
