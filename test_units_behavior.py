from Units import Units

# Test 1: 1000ml to US
u1 = Units(1000.0, "ml")
qty1, unit1 = u1.get_quantity("US", 1.0)
print(f"1000ml -> US: {qty1} {unit1}")

# Test 2: 1000000g to metric
u2 = Units(1000000.0, "g")
qty2, unit2 = u2.get_quantity("metric", 1.0)
print(f"1000000g -> metric: {qty2} {unit2}")

# Test 3: "Cup" (capital) to metric
u3 = Units(1.0, "Cup")
qty3, unit3 = u3.get_quantity("metric", 1.0)
print(f"1Cup -> metric: {qty3} {unit3}")
