#!/usr/bin/env python3

import psutil
import asyncio
import time
import matplotlib.pyplot as plt


# stop flag
stop_requested = False


# track data over time
cpu_usage_history = []
ram_usage_history = []
cpu_time_history = []
ram_time_history = []

async def check_ram_usage(start_time):
    global stop_requested
    while True:
        current_time = time.time() - start_time
        ram_usage = psutil.virtual_memory().percent
        ram_usage_history.append(ram_usage)
        ram_time_history.append(current_time)
        await asyncio.sleep(0)
        if stop_requested:
            #print("[RAM Poller] Stop requested. Exiting RAM poller.")
            return "ABORTED"
        if ram_usage >= 60:
            print(f"[RAM Poller] High RAM usage detected: {ram_usage}%")
            print("[RAM Poller] ALERT: RAM Spike Detected! Aborting Diagnostics.")
            stop_requested = True
            return "STOP"
        
        print(f"[RAM Poller] RAM Usage: {ram_usage}%")
        await asyncio.sleep(0.5)  # yields control back to the event loop

async def check_cpu_usage(start_time):
    global stop_requested
    while True:
        current_time = time.time() - start_time
        cpu_usage = psutil.cpu_percent()
        cpu_usage_history.append(cpu_usage)
        cpu_time_history.append(current_time)
        await asyncio.sleep(0)
        if stop_requested:
            #print("[CPU Poller] Stop requested. Exiting CPU poller.")
            return "ABORTED"
        if cpu_usage >= 60:
            print(f"[CPU Poller] High CPU usage detected: {cpu_usage}%")
            print("[CPU Poller] ALERT: CPU Spike Detected! Aborting Diagnostics.")
            stop_requested = True
            return "STOP"
        
        print(f"[CPU Poller] CPU Usage: {cpu_usage}%")
        await asyncio.sleep(0.5)  # yields control back to the event loop

async def countdown(start_time, duration=10):
    global stop_requested
    while True: #for count in range(10, 0, -1):
        await asyncio.sleep(0)
        if stop_requested:
            #print("[Timer Loop] Stop requested. Exiting countdown.")
            return "ABORTED"
        
        elapsed_time = time.time() - start_time
        if elapsed_time >= duration:
            print(f"[Timer Loop] Time limit of {duration} seconds reached. Stopping diagnostics.")
            stop_requested = True
            return "DONE"
        print(f"[Timer Loop] Checking Diagnostics... {duration - elapsed_time:.1f}s remaining") #print(f"[Timer Loop] Checking... {count}")
        await asyncio.sleep(1)  # yields control back to the event loop
    return "DONE"

async def main():
    start_time = time.time()
    # Run both tasks concurrently
    poller_task = asyncio.create_task(check_cpu_usage(start_time))
    memory_task = asyncio.create_task(check_ram_usage(start_time))
    countdown_task = asyncio.create_task(countdown(start_time, duration=10))
    
    done, pending = await asyncio.wait(
        [poller_task, memory_task, countdown_task],
        return_when=asyncio.FIRST_COMPLETED
    )
    
    #cancel any pending tasks
    for task in pending:
        task.cancel()


def generate_graph():
    # plot CPU line
    # The 'o-' tells matplotlib to draw lines AND circle markers on the data points
    plt.plot(cpu_time_history, cpu_usage_history, 'o-', label='CPU Usage (%)', color='red')
    plt.plot(ram_time_history, ram_usage_history, 'o-', label='RAM Usage (%)', color='blue')
    
    #customize the graph
    plt.xlabel('Time (seconds)')
    plt.ylabel('Usage Percentage (%)')
    plt.title('CPU and RAM Usage Over Time')
    plt.legend()
    plt.grid(True)
    plt.savefig('usage_graph.png')
    plt.show()
    

if __name__ == '__main__':
    asyncio.run(main())
    print(cpu_usage_history)
    print(ram_usage_history)
    print(cpu_time_history)
    print(ram_time_history)
    
    generate_graph()
