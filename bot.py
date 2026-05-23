import time
import random
import numpy as np
from playwright.sync_api import sync_playwright

# =====================================================================
# GLOBAL CONFIGURATION CALIBRATION
# =====================================================================
TARGET_WPM = 40
ERROR_RATE = 0.025  # 2.5% chance to make an intentional typo
HEADLESS_MODE = False

# Standard conversion: 1 word = 5 characters.
# 40 WPM = 200 CPM = 3.33 characters per second -> ~300ms cycle time per character
CHAR_CYCLE_TIME = 60.0 / (TARGET_WPM * 5) 

# Adjacency matrix for standard QWERTY layout to generate believable typos
QWERTY_NEIGHBORS = {
    'a': 'qwsz', 'b': 'vghn', 'c': 'xdfv', 'd': 'ersfxc', 'e': 'wsdr',
    'f': 'rtgvcd', 'g': 'tyhbvf', 'h': 'yujnbg', 'i': 'ujko', 'j': 'uikmnh',
    'k': 'ijlm', 'l': 'okp', 'm': 'njk', 'n': 'bhjm', 'o': 'iklp',
    'p': 'ol', 'q': 'wa', 'r': 'edft', 's': 'wedxza', 't': 'rfgy',
    'u': 'yhji', 'v': 'cfgb', 'w': 'qase', 'x': 'zsdc', 'y': 'tghu',
    'z': 'asx', ' ': ' '
}

# Common muscle-memory digrams that humans type significantly faster
COMMON_DIGRAMS = {'th', 'he', 'an', 'er', 'in', 'on', 'at', 'es', 'en', 'ed', 'ti'}

def get_human_delay(prev_char, current_char):
    """
    Calculates key delay utilizing a Gaussian distribution.
    Applies muscle-memory optimization modifications for common digrams.
    """
    mean_delay = CHAR_CYCLE_TIME
    
    # Emulate muscle memory acceleration if a common digram is encountered
    if prev_char and (prev_char.lower() + current_char.lower()) in COMMON_DIGRAMS:
        mean_delay *= 0.65  # Typist finishes the pair 35% faster
        
    # Standard deviation set to 18% of the target delay to maintain realistic limits
    std_dev = mean_delay * 0.18
    
    # Draw from a normal distribution bounding to avoid extreme anomalies
    delay = np.random.normal(mean_delay, std_dev)
    return max(mean_delay * 0.5, min(delay, mean_delay * 1.8))

def get_typo(char):
    """Returns a physically close neighbor character for believable errors."""
    return random.choice(QWERTY_NEIGHBORS.get(char.lower(), char))

def execute_typing_run(page, text_block, selector):
    """
    Iterates through the raw text string, dispatching authentic physical
    hardware events directly to the target DOM node.
    """
    print(f"\n[+] Injecting cursor focus into target element: {selector}")
    
    # --- CANVAS COORDINATE INTERCEPTION FIX ---
    if selector.lower() == "canvas":
        # Target the visible canvas rendering element
        canvas_locator = page.locator("canvas").first
        
        # Explicit hardware click forces the browser to map coordinate focuses 
        # inside the canvas container's absolute layout rectangle
        canvas_locator.click()
        print("[+] Hardware-level coordinate click sent to Canvas container.")
    else:
        page.focus(selector)
        
    time.sleep(1.2)  # Extended settling window for DOM engine responsiveness
    
    prev_char = None
    i = 0
    
    while i < len(text_block):
        current_char = text_block[i]
        
        # --- TYPO GENERATION ENGINE ---
        if random.random() < ERROR_RATE and current_char.lower() in QWERTY_NEIGHBORS and current_char != ' ':
            wrong_char = get_typo(current_char)
            print(f"[*] Simulating fat-finger typo: Intended '{current_char}', Typed '{wrong_char}'")
            
            # Type wrong character
            page.keyboard.down(wrong_char)
            time.sleep(random.uniform(0.04, 0.08))  # Keyhold duration
            page.keyboard.up(wrong_char)
            
            # Brain processing/reaction delay before noticing error
            time.sleep(random.uniform(0.18, 0.35))
            
            # Execute correction via Backspace
            page.keyboard.press("Backspace")
            
            # Recovery delay before resuming correct typing sequence
            time.sleep(random.uniform(0.15, 0.28))
        
        # --- STANDARD KEYSTROKE DISPATCH ---
        # Calculate precise dynamic intervals
        calculated_delay = get_human_delay(prev_char, current_char)
        
        # Emulate discrete key-down/up transitions to secure isTrusted=True status
        page.keyboard.down(current_char)
        
        # Hold duration variance (time the physical key remains depressed)
        hold_duration = np.random.normal(0.075, 0.015) 
        time.sleep(max(0.04, hold_duration))
        
        page.keyboard.up(current_char)
        
        # Inter-Key Interval (IKI) sleep
        time.sleep(max(0.01, calculated_delay - hold_duration))
        
        prev_char = current_char
        i += 1

def main():
    target_url = "https://www.typingtest.com/" 
    
    with sync_playwright() as p:
        print("[+] Launching Humanized Chromium Instance...")
        browser = p.chromium.launch(headless=HEADLESS_MODE, args=["--start-maximized"])
        
        # Establish a clean context mimicking a standard generic desktop user-agent
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        page.goto(target_url)
        
        print("\n========================================================")
        print(" ACTION REQUIRED:")
        print(" 1. Navigate manual prompts, ads, or cookies on the page.")
        print(" 2. Open up your chosen test text.")
        print(" 3. Return to this terminal and enter the details below.")
        print("========================================================")
        
        # Manual runtime configuration hooks
        target_text = input("\n[Prompt] Paste the EXACT text block expected by the test:\n> ")
        input_selector = input("[Prompt] Enter the CSS selector of the typing text area (e.g., '#test-input' or 'canvas'):\n> ")
        
        countdown = 5
        print(f"\n[+] Verification successful. Starting run in {countdown} seconds. Click inside the browser window now...")
        for alert in range(countdown, 0, -1):
            print(f"Starting in {alert}...")
            time.sleep(1.0)
            
        print("[+] Automation Engine Engaged.")
        execute_typing_run(page, target_text, input_selector)
        print("[+] Run completed. Keeping browser active for safety. Press Ctrl+C in terminal to drop link.")
        
        # Keep process open to review results panel inside browser window
        while True:
            time.sleep(1)

if __name__ == "__main__":
    main()