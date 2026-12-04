from flask import render_template, request
from extensions import app, model
from app.models import Player, TrainingSession, Medical_Record


@app.route('/ai_selection', methods=['POST'])
def ai_selection():
    opponent = request.form.get('opponent')
    all_players = Player.query.filter_by(Availability='Active').all()

    # 1. Prepare the squad list for the AI
    squad_data = []
    for p in all_players:
        # We include position and any stats you've tracked
        squad_data.append(f"{p.FirstName} {p.LastName} ({p.Position})")

    squad_string = ", ".join(squad_data)

    # 2. Ask Gemini to be the Coach
    prompt = f"""
    You are the Tactical Analyst for LAMAR FC. 
    Opponent: {opponent}
    Available Squad: {squad_string}

    Task:
    1. Select the BEST 18 players for this specific matchday.
    2. Format the response as: 
       - STARTING XI: [List 11 players]
       - BENCH: [List 7 players]
       - TACTICAL REASONING: [Explain why this 18 is best against {opponent} in 2 sentences]
    """

    response = model.generate_content(prompt)

    # In your app.py, make sure you are passing the list
    return render_template('analytics/ai_selection.html',
                           title=f"Tactical Plan vs {opponent}",
                           report=response.text,
                           players=all_players)  # <--- THIS is what the HTML is missing!


@app.route('/ai_analytics')
def ai_analytics():
    all_players = Player.query.all()
    high_risk_players = []

    for player in all_players:
        med = Medical_Record.query.filter_by(PlayerID=player.PlayerID).order_by(Medical_Record.RecordID.desc()).first()
        # Ensure your class name matches (TrainingSession vs Training_Session)
        train = TrainingSession.query.order_by(TrainingSession.SessionID.desc()).first()

        if med and train:
            if med.MuscleSorenessScore > 7 and train.IntensityLevel > 7:
                high_risk_players.append(f"{player.FirstName} {player.LastName} (Soreness: {med.MuscleSorenessScore}/10)")

    # --- GEMINI INTEGRATION ---
    if high_risk_players:
        player_list = ", ".join(high_risk_players)
        prompt = f"""
        As a Head Trainer for Georgia Southern, analyze these high-risk players: {player_list}.
        The team just finished a high-intensity session (>7/10). 
        1. Summarize the risk to the squad.
        2. Give 2 specific recovery instructions for these players (e.g., cold plunge, limited reps).
        """
    else:
        prompt = "The football team has no high-risk recovery alerts today. Give a 1-sentence motivational quote for a 'Green Light' practice."

    response = model.generate_content(prompt)
    ai_advice = response.text

    # Pass BOTH your list and the AI advice to the template
    return render_template('analytics/ai_results.html',
                           risks=high_risk_players,
                           ai_advice=ai_advice)


# New AI Scout Route
@app.route('/ai_scout/<int:player_id>')
def ai_scout(player_id):
    player = Player.query.get_or_404(player_id)

    # Context for the AI: Using your DB data!
    prompt = f"""
    You are a professional football scout. Analyze this player:
    Name: {player.FirstName} {player.LastName}
    Position: {player.Position}
    Status: {player.Availability}

    Provide a short 3-sentence professional scouting report and a 
    training recommendation based on their position.
    """

    response = model.generate_content(prompt)

    # We'll pass the AI text to a new template
    return render_template('analytics/ai_report.html', player=player, report=response.text)
