"""Product catalogue and sales calculations."""
from datetime import date

PRODUCTS = {
    'T-Shirt': (500, 800),
    'Hoodies': (1500, 2200),
    'Jackets': (2000, 3000),
    'Jeans': (1200, 1800)
}

def calculate_sales(price, quantity):
    return price * quantity


def calculate_profit(price, cost, quantity):
    return (price - cost) * quantity


def summarize(records, target):
    totals = {}
    for name in PRODUCTS:
        totals[name] = {'qty': 0, 'sales': 0, 'profit': 0}
    for record in records:
        p = totals[record['product']]
        p['qty'] += record['quantity']
        p['sales'] += calculate_sales(record['price'], record['quantity'])
        p['profit'] += calculate_profit(record['price'], record['cost'], record['quantity'])
    sales = sum(p['sales'] for p in totals.values())
    profit = sum(p['profit'] for p in totals.values())
    units = sum(p['qty'] for p in totals.values())
    sold_types = sum(1 for p in totals.values() if p['qty'] > 0)
    dates = [date.fromisoformat(r['date']) for r in records]
    days = (max(dates) - min(dates)).days + 1 if dates else 0
    best = max(totals, key=lambda name: totals[name]['qty']) if units else None
    best_names = ', '.join(name for name in totals if best and
                           totals[name]['qty'] == totals[best]['qty']) or '-'
    return {'products': totals, 'sales': sales, 'profit': profit, 'units': units,
            'average_product': sales / sold_types if sold_types else 0,
            'average_daily': sales / days if days else 0,
            'days': days, 'best': best_names,
            'period': f'{min(dates)} to {max(dates)}' if dates else 'No sales yet',
            'percentage': sales / target * 100 if target > 0 else 0,
            'remaining': max(0, target - sales)}


