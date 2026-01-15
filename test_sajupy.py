import sajupy
import json

# Example: 1999-08-28 12:02 KST
# Based on README 10.1
result = sajupy.calculate_saju(
    year=1999,
    month=8,
    day=28,
    hour=12,
    minute=2,
    use_solar_time=False,
    utc_offset=9,
    early_zi_time=True
)

details = sajupy.get_saju_details(result)
print(json.dumps(details, indent=2, ensure_ascii=False))
