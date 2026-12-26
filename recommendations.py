def get_recommendations(sleep, study, screen, mood, level):
    """Simple rule-based advice. Returns the pet's mood, a pet message and a list of tips."""
    tips = []

    # Sleep rules
    if sleep < 6:
        tips.append(f"You slept {sleep:g} hours. Try going to bed 30 minutes earlier tonight.")
    elif sleep < 7:
        tips.append(f"{sleep:g} hours of sleep is a little short. Aim for 7 to 9 hours when you can.")
    else:
        tips.append("Your sleep looks healthy. Keep your bedtime steady.")

    # Screen-time rules
    if screen >= 9:
        tips.append(f"Screen time is very high ({screen:g} h). Take a 10-minute break every hour and keep screens off for the last 30 minutes before bed.")
    elif screen >= 6:
        tips.append(f"Screen time is on the high side ({screen:g} h). Try a short screen break and look at something far away for a minute.")

    # Study-break rules
    if study >= 8:
        tips.append(f"That is a long study day ({study:g} h). Study in blocks of 25 to 50 minutes with a 5-minute break after each.")
    elif study >= 6:
        tips.append(f"You studied {study:g} hours. Plan one longer break for a walk or a meal away from your desk.")

    # Mood rules (mood is optional)
    if mood is not None:
        if mood <= 2:
            tips.append("Your mood is low today. Try a short walk or talk to a friend you trust.")
            if mood == 1:
                tips.append("If you feel low for many days in a row, please talk to a counsellor, a doctor or someone you trust.")
        elif mood >= 4:
            tips.append("Good mood today! Notice what helped, and repeat it tomorrow.")

    pet = {
        "Low": ("happy", "I feel calm today. Keep it up!"),
        "Medium": ("okay", "I feel a little tense. Small breaks would help us both."),
        "High": ("worried", "I feel stressed today. Let's pick one small thing and do it together."),
    }
    pet_mood, pet_message = pet.get(level, ("okay", "I'm here with you."))

    return {"pet_mood": pet_mood, "pet_message": pet_message, "tips": tips}
