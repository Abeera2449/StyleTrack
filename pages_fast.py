"""StyleTrack browser dashboard. MicroPython, no custom JavaScript."""
import json

PRODUCTS = {"T-Shirt": (500, 800), "Hoodies": (1500, 2200),
            "Jackets": (2000, 3000), "Jeans": (1200, 1800)}


def calculate_sales(price, quantity):
    return price * quantity


def calculate_profit(price, cost, quantity):
    return (price - cost) * quantity


def day_number(text):
    # Gregorian date arithmetic without the CPython datetime library.
    y, m, d = [int(x) for x in text.split('-')]
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    months = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if not (1 <= y <= 9999 and 1 <= m <= 12 and 1 <= d <= months[m-1]):
        raise ValueError('Enter a valid date.')
    prev = y - 1
    if text != '%04d-%02d-%02d' % (y, m, d):
        raise ValueError('Enter a valid date.')
    return 365*prev + prev//4 - prev//100 + prev//400 + sum(months[:m-1]) + d


def summarize(records, target):
    totals = {name: {'qty': 0, 'sales': 0, 'profit': 0} for name in PRODUCTS}
    dates = []
    for row in records:
        p = totals[row['product']]
        q = row['quantity']
        p['qty'] += q
        p['sales'] += calculate_sales(row['price'], q)
        p['profit'] += calculate_profit(row['price'], row['cost'], q)
        dates.append(row['date'])
    sales = sum(p['sales'] for p in totals.values())
    profit = sum(p['profit'] for p in totals.values())
    units = sum(p['qty'] for p in totals.values())
    sold_types = sum(1 for p in totals.values() if p['qty'] > 0)
    days = day_number(max(dates)) - day_number(min(dates)) + 1 if dates else 0
    best_qty = max(p['qty'] for p in totals.values())
    best = ', '.join(name for name in totals if totals[name]['qty'] == best_qty) if units else '-'
    return {'products': totals, 'sales': sales, 'profit': profit, 'units': units,
            'average_product': sales / sold_types if sold_types else 0,
            'average_daily': sales / days if days else 0,
            'best': best, 'period': min(dates)+' to '+max(dates) if dates else 'No sales yet',
            'percentage': sales / target * 100 if target else 0,
            'remaining': max(0, target-sales)}


def money(value):
    cents = int(round(abs(value)*100))
    digits = str(cents//100)
    groups = []
    while digits:
        groups.insert(0, digits[-3:])
        digits = digits[:-3]
    return ('-Rs. ' if value < 0 else 'Rs. ') + ','.join(groups) + ('.%02d' % (cents%100))


def start():
    from pyscript import document, window
    from pyscript.ffi import create_proxy
    def el(name):
        return document.getElementById(name)
    def text(name, value):
        el(name).textContent = str(value)
    key = 'styletrack-sales-v1:' + str(window.location.pathname)
    records = []
    target = 50000
    warning = ''
    try:
        saved = window.localStorage.getItem(key)
        if saved and str(saved) not in ('null', 'undefined', 'None'):
            data = json.loads(str(saved))
            loaded = data['records']
            new_target = int(data['target'])
            if not 0 < new_target <= 1000000000000:
                raise ValueError('Invalid saved target')
            for row in loaded:
                if row['product'] not in PRODUCTS or not 0 < int(row['quantity']) <= 1000000:
                    raise ValueError('Invalid saved product')
                day_number(row['date'])
                row['quantity'] = int(row['quantity'])
                row['cost'], row['price'] = PRODUCTS[row['product']]
            records = loaded
            target = new_target
    except Exception:
        warning = 'Saved browser records could not be loaded.'

    def save():
        nonlocal warning
        try:
            window.localStorage.setItem(key, json.dumps({'records': records, 'target': target}))
        except Exception:
            warning = 'Browser storage unavailable; changes may be lost on reload.'

    def refresh():
        report = summarize(records, target)
        for name in ('sales','profit','average_product','average_daily'):
            text(name, money(report[name]))
        for name in ('units','best','period'):
            text(name, report[name])
        text('percentage', '%.1f%%' % report['percentage'])
        el('progress').value = min(100, report['percentage'])
        text('target_status', 'Target achieved' if report['sales'] >= target else 'Remaining: '+money(report['remaining']))
        el('target').value = str(target)
        text('total_units', report['units']); text('total_sales', money(report['sales'])); text('total_profit', money(report['profit']))
        rows = []; chart = []
        maximum = max(1, max(p['sales'] for p in report['products'].values()))
        for name in PRODUCTS:
            p = report['products'][name]
            cost, price = PRODUCTS[name]
            vals = (name, money(cost), money(price), p['qty'], money(p['sales']), money(p['profit']))
            rows.append('<tr>'+''.join('<td>%s</td>' % v for v in vals)+'</tr>')
            chart.append('<div class="chart-item"><b>%s</b>' % name)
            for css, amount in [('sales', p['sales']), ('profit', p['profit'])]:
                width = min(100, max(0, amount/maximum*100))
                chart.append('<div class="bar-row"><div class="track"><div class="bar %s" style="width:%.2f%%"></div></div><span>%s</span></div>' % (css,width,money(amount)))
            chart.append('</div>')
        el('product_rows').innerHTML = ''.join(rows)
        el('chart').innerHTML = ''.join(chart)
        history = []
        for i, row in enumerate(records):
            q = row['quantity']
            # Only validated catalogue names and canonical dates are rendered.
            date_text = row['date']
            vals = (date_text, row['product'], q, money(calculate_sales(row['price'],q)), money(calculate_profit(row['price'],row['cost'],q)))
            history.append('<tr>'+''.join('<td>%s</td>' % v for v in vals)+'<td><button type="button" class="delete" data-index="%d">Delete</button></td></tr>' % i)
        el('history').innerHTML = ''.join(history) or '<tr><td colspan="6">No sales recorded yet.</td></tr>'
        text('runtime_status', warning or 'Dashboard ready. Sales are saved in this browser.')

    def add(event):
        event.preventDefault()
        try:
            name = str(el('product').value)
            q = int(str(el('quantity').value))
            day = str(el('date').value)
            day_number(day)
            if name not in PRODUCTS or not 0 < q <= 1000000:
                raise ValueError('Select a product and enter a positive quantity.')
            cost, price = PRODUCTS[name]
            records.append({'date':day,'product':name,'quantity':q,'cost':cost,'price':price})
            save(); refresh(); el('quantity').value = ''
            text('error','')
        except Exception as exc:
            text('error',str(exc))

    def update_target(event):
        nonlocal target
        event.preventDefault()
        try:
            value = int(str(el('target').value))
            if not 0 < value <= 1000000000000:
                raise ValueError('Enter a positive target up to 1 trillion.')
            target = value
            save(); refresh(); text('error','')
        except Exception as exc:
            text('error',str(exc))

    def delete(event):
        try:
            index = event.target.getAttribute('data-index')
            if index is None or str(index) in ('null','undefined','None'):
                return
            i = int(str(index))
            if 0 <= i < len(records):
                records.pop(i); save(); refresh(); text('error','')
        except Exception as exc:
            text('error',str(exc))

    # Browser local date, no datetime dependency.
    now = window.Date.new()
    el('date').value = '%04d-%02d-%02d' % (now.getFullYear(), now.getMonth()+1, now.getDate())
    refresh()
    el('add_form').addEventListener('submit', create_proxy(add))
    el('target_form').addEventListener('submit', create_proxy(update_target))
    el('history').addEventListener('click', create_proxy(delete))
    el('add_button').disabled = False
    el('target_button').disabled = False


if __name__ == '__main__':
    try:
        start()
    except Exception as exc:
        from pyscript import document
        document.getElementById('runtime_status').textContent = 'Python startup error: '+str(exc)
        raise
