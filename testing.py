subjects = ["LADC", "PPS", "PP", "BEE"]
attendance_data = {}

print("Attendance Calculator\n")

for subject in subjects:
    print(f"--- {subject} ---")
    total = int(input(f"Enter total classes held for {subject}: "))
    attended = int(input(f"Enter classes attended for {subject}: "))

    percentage = (attended / total) * 100

    classes_can_miss = 0
    temp_total = total
    temp_attended = attended

    while (temp_attended / temp_total) * 100 >= 80:
        temp_total += 1
        classes_can_miss += 1

    classes_needed = 0
    if percentage < 80:
        temp_attended = attended
        temp_total = total

        while (temp_attended / temp_total) * 100 < 80:
            temp_attended += 1
            temp_total += 1
            classes_needed += 1

    attendance_data[subject] = {
        "percentage": percentage,
        "classes_can_miss": classes_can_miss,
        "classes_needed": classes_needed
    }
    print()

print("\n" + "="*60)
print("ATTENDANCE OVERVIEW")
print("="*60)
print(f"{'Subject':<10} {'Attendance %':<15} {'Can Miss':<12} {'Need to Attend'}")
print("-"*60)

for subject, data in attendance_data.items():
    status = f"{data['classes_needed']}" if data['percentage'] < 80 else "Above 80%"
    print(f"{subject:<10} {data['percentage']:<14.2f} {data['classes_can_miss']:<12} {status}")

print("="*60)
3
total_subjects = len(subjects)
subjects_above_80 = sum(1 for data in attendance_data.values() if data['percentage'] >= 80)

print(f"\nOverall: {subjects_above_80}/{total_subjects} subjects above 80% attendance")
