def bmi(weight_kg, height_m):
    bmi_val = weight_kg / height_m**2
    if bmi_val < 18.5:
        category = "Underweight"
    elif bmi_val < 25:
        category = "Normal"
    elif bmi_val < 30:
        category = "Overweight"
    else:
        category = "Obese"
    return round(bmi_val, 2), category

print(bmi(70, 1.75))
