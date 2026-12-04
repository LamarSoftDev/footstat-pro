from flask import render_template, request, redirect, url_for
from extensions import app, db
from app.models import Player, Team, TrainingSession, Medical_Record


@app.route('/add_team', methods=['GET', 'POST'])
def add_team():
    if request.method == 'POST':
        name = request.form.get('team_name')
        stadium = request.form.get('stadium')

        # Save to the 'Team' table
        new_team = Team(TeamName=name, HomeStadium=stadium)
        db.session.add(new_team)
        db.session.commit()

        return redirect(url_for('index'))  # Goes back to Command Center

    return render_template('teams/add_team.html')


# @app.route('/roster')
# def roster():
#     # Fetch all players and their associated team info
#     all_players = Player.query.all()
#     return render_template('players/roster.html', players=all_players)
@app.route('/roster')
def roster():
    players = Player.query.all()
    search_query = request.args.get('search')
    if search_query:
        # Search by First Name, Last Name, OR Jersey Number
        players = Player.query.filter(
            (Player.FirstName.like(f'%{search_query}%')) |
            (Player.LastName.like(f'%{search_query}%')) |
            (Player.JerseyNumber == search_query if search_query.isdigit() else False)
        ).all()
    else:
        players = Player.query.all()
    # We will attach a 'status' and 'color' to each player object dynamically
    for p in players:
        # Get latest records
        med = Medical_Record.query.filter_by(PlayerID=p.PlayerID).order_by(Medical_Record.RecordID.desc()).first()
        train = TrainingSession.query.filter_by(PlayerID=p.PlayerID).order_by(TrainingSession.SessionID.desc()).first()

        # Logic for the Badge
        if med and train and med.MuscleSorenessScore >= 7 and train.IntensityLevel >= 7:
            p.status = "HIGH RISK"
            p.status_color = "#dc3545"  # Red
        elif med and med.MuscleSorenessScore >= 5:
            p.status = "CAUTION"
            p.status_color = "#ffc107"  # Yellow/Gold
        else:
            p.status = "CLEAR"
            p.status_color = "#28a745"  # Green

    return render_template('players/roster.html', players=players)


@app.route('/player/<int:player_id>')
def player_detail(player_id):
    # 1. Find the specific player by their ID
    player = Player.query.get_or_404(player_id)

    # 2. Get their latest medical record
    latest_medical = Medical_Record.query.filter_by(PlayerID=player_id).order_by(Medical_Record.RecordID.desc()).first()

    # 3. Get their last 3 training sessions
    recent_training = TrainingSession.query.filter_by(PlayerID=player_id).order_by(
        TrainingSession.SessionID.desc()).limit(3).all()

    # 4. Show the player's personal dashboard (your index.html)
    return render_template('players/player_detail.html',
                           player=player,
                           medical=latest_medical,
                           training_sessions=recent_training)


@app.route('/toggle_status/<int:player_id>', methods=['POST'])
def toggle_status(player_id):
    player = Player.query.get_or_404(player_id)

    # Flip the status
    if player.Availability == 'Active':
        player.Availability = 'Injured'
    else:
        player.Availability = 'Active'

    db.session.commit()
    return redirect(url_for('player_detail', player_id=player_id))
