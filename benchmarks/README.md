# Live cross-reference check

```bash
python3 cross_ref_test.py
```

It sends three public part numbers to the live server and checks the JSON that comes back.

| Sent | Expected part | Why |
|---|---|---|
| `109685` | `065225` | cross-reference to an AD-9 air dryer |
| `1673827C91` | `065225` | another cross-reference to the same dryer |
| `RE66153` | `RE66153` | direct part number, fuel lift pump listed for John Deere |

It exits with 0 when all three pass. It checks the format of the answers, not the size or accuracy of the whole
catalog. A case can fail later if the store stops selling that part. Times depend on your connection.
