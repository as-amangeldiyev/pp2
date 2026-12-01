from datetime import date, datetime, timedelta, timezone
import re
import string
a = input().split()
date1 = datetime.strptime(a[0], "%Y-%d-%m")
date2 = datetime.strptime(a[1], "%Y-%d-%m")

print(abs((date1-date2).total_seconds()/60))
