"""Render the dashboard using HTML and Python's built-in template library."""
from datetime import date
from html import escape
from pathlib import Path
from string import Template
from backend import PRODUCTS, summarize, calculate_sales, calculate_profit

ROOT = Path(__file__).resolve().parent

def money(value):
    return f'Rs. {value:,.2f}'

def render_dashboard(records, target, error=''):
    report = summarize(records, target)
    metrics = ''
    for title, value in [('Total sales', money(report['sales'])),
                         ('Gross profit', money(report['profit'])),
                         ('Average product sales', money(report['average_product'])),
                         ('Average daily sales', money(report['average_daily'])),
                         ('Units sold', report['units']), ('Best seller by units', report['best'])]:
        metrics += f'<article class="metric"><span>{title}</span><strong>{escape(str(value))}</strong></article>'
    options = ''.join(f'<option>{escape(name)}</option>' for name in PRODUCTS)
    product_rows, chart, history = '', '', ''
    maximum = max(1, *(p['sales'] for p in report['products'].values()))
    for name, p in report['products'].items():
        cost, price = PRODUCTS[name]
        product_rows += '<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in (name, money(cost), money(price), p['qty'], money(p['sales']), money(p['profit']))) + '</tr>'
        chart += f'<div class="chart-item"><b>{escape(name)}</b>'
        for css, amount in [('sales', p['sales']), ('profit', p['profit'])]:
            width = min(100, max(0, amount / maximum * 100))
            chart += f'<div class="bar-row"><div class="track"><div class="bar {css}" style="width:{width:.2f}%"></div></div><span>{money(amount)}</span></div>'
        chart += '</div>'
    for i, row in enumerate(records):
        q = row['quantity']
        values = (row['date'], row['product'], q, money(calculate_sales(row['price'], q)), money(calculate_profit(row['price'], row['cost'], q)))
        history += '<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in values)
        history += f'<td><form method="post" action="/"><input type="hidden" name="action" value="delete"><input type="hidden" name="record" value="{i}"><button class="delete">Delete</button></form></td></tr>'
    template = Template((ROOT / 'templates' / 'index.html').read_text(encoding='utf-8'))
    return template.substitute(error=f'<p class="error" role="alert">{escape(error)}</p>' if error else '', period=escape(report['period']), metrics=metrics, options=options, today=date.today().isoformat(), percentage=f"{report['percentage']:.1f}", progress=min(100, report['percentage']), status='Target achieved' if report['sales'] >= target else 'Remaining: ' + money(report['remaining']), target=target, product_rows=product_rows, units=report['units'], sales=money(report['sales']), profit=money(report['profit']), chart=chart, history=history or '<tr><td colspan="6">No sales recorded yet.</td></tr>')
