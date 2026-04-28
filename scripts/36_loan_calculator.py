def loan_payment(principal, annual_rate, years):
    r = annual_rate / 100 / 12
    n = years * 12
    if r == 0:
        return principal / n
    payment = principal * r * (1 + r)**n / ((1 + r)**n - 1)
    return round(payment, 2)

print(f"Monthly payment: ${loan_payment(200000, 5.5, 30)}")
