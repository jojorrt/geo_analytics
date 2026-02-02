import frappe
from frappe import _

@frappe.whitelist()
def get_customer_locations():
    """
    Fetches active customers with valid geographic coordinates.
    Returns a list of dictionaries containing customer details.
    """
    customers = frappe.get_all(
        "Customer",
        fields=["name", "customer_name", "latitude", "longitude"],
        filters={
            "disabled": 0,
            "latitude": ["!=", 0],
            "longitude": ["!=", 0]
        }
    )
    return customers

@frappe.whitelist()
def get_customer_summary(customer):
    """
    Calculates lifetime sales and top ordered items for a specific customer.
    Args:
        customer (str): The Customer ID (e.g., 'CUST-00001').
    Returns:
        A dictionary with total_sales and a list of top_items.
    """
    if not customer:
        frappe.throw(_("Customer ID is required."))

    # Calculate total sales from submitted Sales Invoices
    total_sales = frappe.db.get_value(
        "Sales Invoice",
        filters={"customer": customer, "docstatus": 1},
        fieldname="grand_total",
        aggregate="SUM"
    ) or 0

    # Get the top 5 most frequently ordered items by quantity
    top_items = frappe.get_all(
        "Sales Invoice Item",
        fields=["item_name", "SUM(qty) as total_qty"],
        filters={"parent": ["in", frappe.get_all("Sales Invoice", filters={"customer": customer, "docstatus": 1}, pluck="name")]},
        group_by="item_name",
        order_by="total_qty DESC",
        limit=5
    )

    return {
        "total_sales": total_sales,
        "stock_summary": top_items
    }
