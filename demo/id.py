def GenerateNewCode():
    last_record = 'SOCIETYZ-6364'

    if last_record:
        old_code = last_record.strip()
        number_part = old_code.split('-')[1]  
        new_number = int(number_part) + 1
    else:
        new_number = 6364

    return f"SOCIETYZ-{new_number}"

print(GenerateNewCode())