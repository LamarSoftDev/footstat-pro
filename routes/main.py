from flask import render_template
from flask_login import login_required
from extensions import app
from app.models import Player, TrainingSession, Medical_Record


@app.route('/')
@login_required
def index():
    all_players = Player.query.all()
    total_players = len(all_players)
    recent_trainings = TrainingSession.query.order_by(TrainingSession.SessionDate.desc()).limit(10).all()
    # AI Analytics: Count how many are 'High Risk'
    risk_count = 0
    total_soreness = 0
    count_with_med = 0

    for p in all_players:
        med = Medical_Record.query.filter_by(PlayerID=p.PlayerID).order_by(Medical_Record.RecordID.desc()).first()
        train = TrainingSession.query.filter_by(PlayerID=p.PlayerID).order_by(TrainingSession.SessionID.desc()).first()

        if med:
            total_soreness += med.MuscleSorenessScore
            count_with_med += 1

        # Check if they hit the AI 'High Risk' threshold
        if med and train and med.MuscleSorenessScore >= 6 and train.IntensityLevel >= 6:
            risk_count += 1

    # Calculate average (prevent division by zero)
    avg_soreness = round(total_soreness / count_with_med, 1) if count_with_med > 0 else 0

    return render_template('index.html',
                           total=total_players,
                           risks=risk_count,
                           avg_soreness=avg_soreness)
