#!/usr/nim/env python3

import os, sys
import psutil
import time


if __name__ == '__main__':
    count = 10
    while count > 0:
        print(f"Checking... {count}")
        count -= 1
        time.sleep(1)
        cpu_usage = psutil.cpu_percent()
        print(cpu_usage)
        if cpu_usage >= 5:
            print(f"High CPU usage detected: {cpu_usage}%")
            print("ALERT: CPU Spike Detected! Aborting Diagnostics.")
            sys.exit(0)
    count = 10
        
