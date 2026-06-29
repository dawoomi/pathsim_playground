#!/usr/bin/env python3
"""
Quick test: Compare final SOC with different CV start voltages
"""

import subprocess
import re

def modify_and_test(cv_start_v):
    """Modify simulation_engine.py and run test"""
    
    # Read current file
    with open('/home/dahong/work/pathsim_playground/simulation_engine.py', 'r') as f:
        content = f.read()
    
    # Replace CV_START voltage
    original = r'_CHARGE_VOLTAGE_CV_START_V = 4\.\d+'
    new_content = re.sub(
        original,
        f'_CHARGE_VOLTAGE_CV_START_V = {cv_start_v}',
        content
    )
    
    # Write back
    with open('/home/dahong/work/pathsim_playground/simulation_engine.py', 'w') as f:
        f.write(new_content)
    
    # Run test
    result = subprocess.run(
        'cd /home/dahong/work/pathsim_playground && conda run -n pybamm python test_voltage_timing.py 2>&1',
        shell=True,
        capture_output=True,
        text=True,
        timeout=300
    )
    
    # Extract SOC from output
    output = result.stdout + result.stderr
    
    # Find end SOC
    soc_a_matches = re.findall(r'\[Cycle 2 Charge\].*End SOC:\s*(\d+\.\d+)%', output)
    soc_b_matches = re.findall(r'\[Cycle 2 Charge\].*End SOC:.*\n.*:\s*(\d+\.\d+)%', output)
    
    # Better parsing: look for "End SOC_A" and "End SOC_B"
    lines = output.split('\n')
    soc_a = None
    soc_b = None
    charge_time = None
    cv_time = None
    
    for i, line in enumerate(lines):
        if 'Cycle 2 Charge] Cycle End' in line:
            # Next lines should have SOC info
            for j in range(i, min(i+5, len(lines))):
                if 'End SOC:' in lines[j]:
                    match = re.search(r'(\d+\.\d+)%', lines[j])
                    if match:
                        if soc_a is None:
                            soc_a = float(match.group(1))
                        else:
                            soc_b = float(match.group(1))
                            break
        
        # Extract duration and CC/CV
        if 'Duration:' in line and 'Cycle 2' in '\n'.join(lines[max(0,i-10):i]):
            match = re.search(r'(\d+\.\d+)\s+hours', line)
            if match:
                charge_time = float(match.group(1))
        
        if 'CV phase duration:' in line:
            match = re.search(r'(\d+\.\d+)\s+hours', line)
            if match:
                cv_time = float(match.group(1))
    
    return {
        'cv_start': cv_start_v,
        'soc_a': soc_a,
        'soc_b': soc_b,
        'charge_time': charge_time,
        'cv_time': cv_time,
    }

print("\n" + "="*80)
print("CV START VOLTAGE TUNING: SOC vs TIME TRADE-OFF")
print("="*80)

# Test different voltages
voltages = [4.05, 4.06, 4.07, 4.08]
results = []

for v in voltages:
    print(f"\nTesting CV_start = {v}V...", end='', flush=True)
    try:
        r = modify_and_test(v)
        results.append(r)
        print(f" ✓ Done")
        print(f"  SOC A: {r['soc_a']:.2f}%, B: {r['soc_b']:.2f}%")
        if r['charge_time']:
            print(f"  Charge time: {r['charge_time']:.2f}h (CV: {r['cv_time']:.2f}h)")
    except Exception as e:
        print(f" ✗ Error: {e}")

# Restore original
with open('/home/dahong/work/pathsim_playground/simulation_engine.py', 'r') as f:
    content = f.read()
content = re.sub(
    r'_CHARGE_VOLTAGE_CV_START_V = 4\.\d+',
    '_CHARGE_VOLTAGE_CV_START_V = 4.08',
    content
)
with open('/home/dahong/work/pathsim_playground/simulation_engine.py', 'w') as f:
    f.write(content)

print("\n" + "="*80)
print("COMPARISON TABLE")
print("="*80)

if results:
    print(f"\n{'CV Start':<12} {'SOC A':<10} {'SOC B':<10} {'Avg SOC':<10} {'Charge Time':<12} {'CV Time':<10}")
    print("-" * 75)
    
    for r in results:
        if r['soc_a'] and r['soc_b']:
            avg = (r['soc_a'] + r['soc_b']) / 2
            time_str = f"{r['charge_time']:.2f}h" if r['charge_time'] else "N/A"
            cv_str = f"{r['cv_time']:.2f}h" if r['cv_time'] else "N/A"
            print(f"{r['cv_start']:.2f}V       {r['soc_a']:>8.2f}%  {r['soc_b']:>8.2f}%  {avg:>8.2f}%  {time_str:>10}  {cv_str:>8}")

print("\n" + "="*80)
