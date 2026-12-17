# ================================================================
# ESCAPE THE DISASTER - INTERACTIVE STORY GAME
# ================================================================

# ------------------------------------------------
# SECTION 1 — IMPORTS AND PAGE SETUP
# ------------------------------------------------

import os
import random 
import streamlit as st
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai

IMAGE_DIR = Path(__file__).parent / "images"

if load_dotenv is not None:
    load_dotenv()


api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key and genai is not None else None

st.set_page_config(page_title="Escape The Disaster", page_icon= "🛟", layout="centered")


# ------------------------------------------------
# SECTION 2 — GAME SETUP AND NAVIGATION
# ------------------------------------------------

# Initialise Values Once Only
if "game_started" not in st.session_state:
    st.session_state.game_started = False

# Function - Starting Game
def start_game(name):
   st.session_state.game_started = True
   st.session_state.player_name = name
   st.session_state.health = 50
   st.session_state.max_health = 50
   st.session_state.has_hammer = False
   st.session_state.has_screwdriver = False
   st.session_state.has_spanner = False
   st.session_state.inventory = []
   st.session_state.scenes = [
       "cabin",
       "corridor",
       "dining_hall",
       "engine_room",
       "ballroom",
       "deck",
       "lifeboat"
   ]
   st.session_state.scene_number = 0
   st.session_state.result_type = ""
   st.session_state.result_message = ""
   st.session_state.result_value = ""
   st.session_state.action_complete = False
   st.session_state.lifeboat_choice = None
   st.session_state.lifeboat_roll = None
   st.session_state.game_over = False
   st.session_state.game_over_message = ""

# Function - Restarting The Game
def restart_game():
    st.session_state.clear()
    st.rerun()

def show_game_over():
    st.error("⚓️ You went down with the ship!")
    if st.session_state.game_over_message:
        st.write(st.session_state.game_over_message)
    st.image(IMAGE_DIR / "Going-Down-With-The-Ship.jpeg")
    if st.button("🔄 Play Again", key="game_over_restart"):
        restart_game()
    st.stop()

# Function - Getting The Current Scene
def get_current_scene():
    return st.session_state.scenes[st.session_state.scene_number]

# Function Continuing The Game
def continue_game():
    st.session_state.scene_number += 1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()


# Functions - Results
def set_result(result_type, message, value=""):
    """Save the outcome so it remains visible after a rerun."""
    if result_type == "item" and value:
        add_item(value)
    st.session_state.result_type = result_type
    st.session_state.result_message = message
    st.session_state.result_value = value
    st.session_state.action_complete = True
    st.rerun()

def show_results():
    kind = st.session_state.result_type
    message = st.session_state.result_message
    if kind == "item":
        st.success(f"NEW ITEM: {st.session_state.result_value}")
        st.write(message)
    elif kind == "success":
        st.success(message)
    
    else:
        st.info(message)

def show_continue_button(text = "Continue"):
    if st.button(text):
        continue_game()

# ------------------------------------------------
# SECTION 3 — PLAYER HELPERS
# ------------------------------------------------
def take_damage(amount):
    st.session_state.health -= amount

def heal_player(amount):
    st.session_state.health = min(
        st.session_state.health + amount,
        st.session_state.max_health,
    )

def add_item(item):
    if item not in st.session_state.inventory:
        st.session_state.inventory.append(item)
 
def has_item(item):
    return item in st.session_state.inventory
   
def remove_item(item):
    if item in st.session_state.inventory:
        st.session_state.inventory.remove(item)


# ------------------------------------------------
# SECTION 4 — GEMINI STORY FUNCTION
# ------------------------------------------------
def generate_story(scene, action, outcome, fallback_message):
    if client is None:
        return fallback_message

    inventory_text = ", ".join(st.session_state.inventory)
    
    prompt = f"""
You are a storyteller for a sea disaster adventure game, inspired by the Titanic disaster, called Escape The Disaster.

Player: {st.session_state.player_name}
Scene: {scene}
Health: {st.session_state.health} / {st.session_state.max_health}
Inventory: {inventory_text}

Action: {action}
Outcome: {outcome}

Describe what happens in 30-50 words.

# Constraints
Do not change health or inventory.
Do not introduce new choices.
Do not change the outcome.
Use atmospheric, descriptive language with urgency and drama where necessary.
Use second person.

"""
    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "minimal"}
        )
        if interaction.output_text:
            return interaction.output_text
        return fallback_message
    except Exception as error:
        st.error(f"Gemini error: {error}")
        return fallback_message


# ------------------------------------------------
# SECTION 5 — GAME MECHANICS
#---------------------------------------------
DICE_FACES = {
    1: "⚀",
    2: "⚁",
    3: "⚂",
    4: "⚃",
    5: "⚄",
    6: "⚅",
}

def roll_dice():
    result = random.randint(1, 6)
    display = st.empty()

    for _ in range(10):
        rolling_face = random.choice(list(DICE_FACES.values()))
        display.markdown(f"# {rolling_face}")
        time.sleep(0.08)

    display.markdown(f"# {DICE_FACES[result]}")
    st.caption(f"You rolled a {result}")
    return result

def show_death_animation(message=""):
    display = st.empty()

    for frame in ["💔", "🪦", "💀"]:
        display.markdown(f"# {frame}")
        time.sleep(0.25)

    st.session_state.game_over_message = message
    st.session_state.game_over = True
    st.rerun()

def roll_for_lifeboat_survival():
    if st.session_state.lifeboat_roll is None:
        if st.button("🎲 Roll the dice...", key="lifeboat_survival_roll"):
            st.session_state.lifeboat_roll = roll_dice()

    result = st.session_state.lifeboat_roll
    if result is None:
        return

    if result >= 4:
        st.success(f"You rolled {result}. You Escaped The Disaster!")
        st.image(IMAGE_DIR / "Successfully-Escaped-The-Disaster.jpeg")
    else:
        show_death_animation(f"You rolled {result}. You needed at least 4 to survive.")
  

# ------------------------------------------------
# SECTION 6 — DISPLAY FUNCTIONS
# ------------------------------------------------
def show_room(title, description):
    st.header(title)
    st.write(description)

def show_player_info():
    st.subheader(f" {st.session_state.player_name}")
    leftCol, rightCol = st.columns(2)
    with leftCol:
        st.write(f"Health: {st.session_state.health} / {st.session_state.max_health}")
    with rightCol:
        st.write(f"Inventory: {', '.join(st.session_state.inventory)}")
    st.caption(
        f"Scene {st.session_state.scene_number + 1}"
        f" of {len(st.session_state.scenes)}"
    )
    st.divider()
 
def show_result():
    kind = st.session_state.result_type
    value = st.session_state.result_value

    if kind == "item":
        st.success(f"🎒 NEW ITEM: {value}")
    elif kind == "damage":
        st.error(f"💔 DAMAGE: You lose {value} health.")
    elif kind == "heal":
        st.success(f"💚 HEALED: You recover {value} health.")
    elif kind == "success":
        st.success("✅ Success!")
    else:
        st.info("The struggle continues...")

    st.write(st.session_state.result_message)

def show_continue_button(text="Continue"):
    if st.button(text):
        continue_game()


# ------------------------------------------------
# SECTION 7 — START SCREEN
# ------------------------------------------------

if "game_started" not in st.session_state:
    st.session_state.game_started = False

if not st.session_state.game_started:
    st.image(IMAGE_DIR / "Start-Screen.jpeg")
    st.write("Welcome! Can You Escape The Disaster and Make It To A Lifeboat?")

    st.subheader("Choose Your Character: ")
    entered_name = st.text_input("What is your name? ")
    if st.button("Start Adventure!"):
        if entered_name.strip():
            st.session_state.name = entered_name.strip()
            start_game(entered_name.strip())
            st.rerun()
        else:
            st.warning("Please enter your name first.")


# ------------------------------------------------
# SECTION 8 — MAIN GAME
# ------------------------------------------------
else:
    show_player_info()
    if st.session_state.game_over:
        show_game_over()
        

    scene = get_current_scene()

    if st.session_state.health <= 0:
       #Game-over check: if health is zero, stop the game.
        if st.button("🔄 Try Again"):
            restart_game()
        st.stop()

# =====================================
# SCENE 1 - The Cabin
# =====================================

    if scene == "cabin":
        show_room("🚢 The Cabin", "\n📢 You wake up in your cabin to a loud whirring noise and what sounds like a hand bell. ")
        st.image(IMAGE_DIR / "The-Cabin.jpeg")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("🚪 Go outside and see what's happening."):
                    outcome = "You leave the cabin to investigate further."
                    story = generate_story("The Cabin", "open the door and see what's happening", outcome, "You head into the corridor.")
                    set_result("success", story)
                    st.rerun()
                    show_continue_button()
            with right:
                if st.button("🔊 Wait for an announcement."):
                    outcome = "You choose to wait and see if an announcement comes."
                    story = generate_story("The Cabin", "wait and see if there is an announcement about what's going on", outcome, "You stay in your cabin.")
                    show_death_animation(story)
        else:
            show_result()
            show_continue_button()
        
# =====================================
# SCENE 2 - The Corridor
# =====================================
    elif scene == "corridor":
        show_room("The Corridor", "\nYou go out into the corridor. Everyone is standing around wondering what's going on. There is an officer trying to direct people.")
        st.image(IMAGE_DIR / "The-Corridor.jpeg")
        if not st.session_state.action_complete:
            left, middle, right = st.columns(3)
            with left:
                if st.button("💬 Ask the other passengers."):
                    outcome = "You go up to some other passengers and ask them what's happening."
                    story = generate_story("The Corridor", "talk to some other passengers in the corridor", outcome, "You have wasted time - they know nothing either.")
                    take_damage(10)
                    set_result("failure", story)
                    st.rerun()
            with middle:
                if st.button("🔎 Keep looking yourself."):
                    outcome = "You decide to keep looking around by yourself."
                    story = generate_story("The Corridor", "ignore the other passengers and the officer and keep investigating by yourself", outcome, "You have wasted time - you don't know where to look or what to look for.")
                    take_damage(20)
                    set_result("failure", story)
                    st.rerun()
            with right:
                if st.button("👂 Listen to the officer"):
                    outcome = "You approach the officer and ask what's going on."
                    story = generate_story("The Corridor", "talk to the officer and ask what's going on", outcome, "You learn that the ship might be sinking.")
                    set_result("success", story)
                    st.rerun()
        else:
            show_result()
            show_continue_button()
                    
     
# =====================================
# SCENE 3 - The Dining Hall
# =====================================
    elif scene == "dining_hall":
        show_room("The Dining Hall", "\nYou enter the dining hall. \nSome passengers are still eating. \nOthers are wondering what's happening too.")
        st.image(IMAGE_DIR / "The-Dining-Hall.jpeg")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("😋 Stop and grab something to eat."):
                    outcome = "The player stops to eat some food."
                    story = generate_story("The Dining Hall", "stop quickly for some food because you haven't eaten yet", outcome, "You feel better after some food and stronger.")
                    heal_player(10)
                    set_result("success", story)
                    st.rerun()
            with right:
                if st.button("➡️ Keep going!"):
                    outcome = "The player ignores the food in a panic and keep going."
                    story = generate_story("The Dining Hall", "ignore the food in a panic to escape", outcome, "You feel weak - so much running on an empty stomach.")
                    take_damage(15)
                    set_result("failure", story)
                    st.rerun()
        else: 
            show_result()
            show_continue_button()
                    

# =====================================
# SCENE 4 - The Engine Room
# =====================================
    elif scene == "engine_room":
        show_room("The Engine Room", "\nYou have headed down to the engine room to see why the ship isn't moving anymore.")
        st.image(IMAGE_DIR / "The-Engine-Room.jpeg")
        if not st.session_state.action_complete:
            left, middle, right = st.columns(3)
            with left:
                if st.button("🪛 Take the screwdriver."):
                    outcome = "The player puts the screwdriver in their pocket."
                    story = generate_story("The Engine Room", "puts screwdriver in pocket", outcome, "The screwdriver sticks in your leg when you run and you start bleeding.")
                    take_damage(15)
                    set_result("item", "You have picked up the screwdriver.", "Screwdriver")
                    st.rerun()
            with middle:
                if st.button("🔨 Take the hammer."):
                    outcome = "The player puts the hammer in their pocket."
                    story = generate_story("The Engine Room", "puts hammer in pocket", outcome, "The player has a useful tool.")
                    set_result("item", "You have picked up the hammer - that could be useful!", "🔨 Hammer")
                    st.rerun()
            with right:
                if st.button("Leave both."):
                    outcome = "The player chooses to leave both items."
                    story = generate_story("The Engine Room", "decides to leave both items behind", outcome, "The player leaves empty-handed, clearly underestimating the severity of the situation.")
                    take_damage(5)
                    set_result("damage", story)
                    st.rerun()
        else:
            show_result()
            show_continue_button()
      
# =====================================
# SCENE 5 - The Ballroom
# =====================================
    elif scene == "ballroom":
        show_room("The Ballroom", "\nYou find the ballroom and look around to see if there is anything useful. \nIt's somewhat chaotic and you feel the impending doom!\n\nYou notice a half-empty toolbox in a corner.")
        st.image(IMAGE_DIR / "The-Ballroom.jpeg")
        if not st.session_state.action_complete:
            left, middle, right = st.columns(3)
            with left:
                if st.button("🔧 Take the spanner."):
                    outcome = "The player takes the spanner."
                    story = generate_story("The Ballroom", "decides to take the spanner", outcome, "The player picks up the spanner and takes it with him.")
                    set_result("item", "You have collected a spanner.", "🔧 Spanner")
                    st.rerun()
            with middle:
                if st.button("🛠 Swap the heavy hammer for the spanner"):
                    outcome = "The player takes the spanner and leaves the hammer behind."
                    story = generate_story("The Ballroom", "decides to take the spanner and leave the hammer", outcome, "The player decides to take the spanner and leave the hammer behind to save space and weight")
                    remove_item("Hammer")
                    set_result("item", "You have swapped the spanner for the hammer.", "🔧 Spanner")
                    st.rerun()
            with right:
                if st.button("Leave the spanner."):
                    outcome = "The player ignores the spanner."
                    story = generate_story("The Ballroom", "decides to ignore the spanner", outcome, "The player chooses not to take the spanner.")
                    set_result("success", story)
                    st.rerun()
        else:
            show_result()
            show_continue_button()
       
# =====================================
# SCENE 6 - The Deck
# =====================================
    elif scene == "deck":
        show_room("The Deck", "You now start to panic more and head up top to the deck. \n\nYou know there must be lifeboats and need to find them! \n\nAfter dashing around the deck you find the queues for the lifeboats.\n\nYou finally arrive at the front of the queue.")
        st.image(IMAGE_DIR / "The-Deck.jpeg")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("🚣 Take the last seat in Lifeboat 1."):
                    outcome = "The player chooses Lifeboat 1."
                    story = generate_story("The Deck", "chooses Lifeboat 1 which has 1 seat left", outcome, "The player gets into Lifeboat 1.")
                    st.session_state.lifeboat_choice = 1
                    set_result("success", story)
            with right:
                if st.button("🛶 Wait to be first in Lifeboat 2."):
                    outcome = "The player chooses to wait for Lifeboat 2."
                    story = generate_story("The Deck", "waits to be first into Lifeboat 2", outcome, "The player waits for Lifeboat 2.")
                    st.session_state.lifeboat_choice = 2
                    set_result("success", story)
        else:
            show_result()
            show_continue_button()


# =====================================
# SCENE 7 - The Lifeboat
# =====================================
    elif scene == "lifeboat":
        if st.session_state.lifeboat_choice == 1:
            show_room("The Lifeboat", "You're relieved to get a seat in a lifeboat. \n\nHowever, your relief is short-lived...\n\nYou are too heavy for the lifeboat with the items in your inventory!")
            st.image(IMAGE_DIR / "The-Lifeboat.jpeg")
            st.write("However, you have a last chance to Escape The Disaster. \n\nRoll a dice to see if throwing your inventory overboard makes a difference. \nYou need a 4 or higher to survive!")
            roll_for_lifeboat_survival()
        elif st.session_state.lifeboat_choice == 2:
            show_room("The Lifeboat", "You're relieved to get a seat in a lifeboat. \n\nHowever, your relief is short-lived...\n\nYou are first in the lifeboat and there is a problem with the winch!")
            st.image(IMAGE_DIR / "The-Lifeboat.jpeg")
            st.write("\n\nHowever, you have a last chance to Escape The Disaster. \n\nYou can roll a dice if you have the hammer. \nYou need a 4 or higher to survive!")
            if has_item("Hammer"):
                roll_for_lifeboat_survival()
            else:
                show_death_animation("Unfortunately, you don't have the hammer.")

    else:
        show_death_animation("You didn't choose a lifeboat.")

st.divider()