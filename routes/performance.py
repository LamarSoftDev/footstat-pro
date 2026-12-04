from datetime import datetime
from flask import render_template, request, redirect, url_for
from sqlalchemy import func
from extensions import app, db
from app.models import Player, Match, Player_Performance, TrainingSession


@app.route('/stats')
def stats():
    # 1. Get the selected MatchID from the URL (defaults to 'all')
    selected_match = request.args.get('match_id', 'all')

    all_players = Player.query.all()
    all_matches = Match.query.order_by(Match.MatchDate.desc()).all()
    player_stats = []

    for p in all_players:
        # 2. Start the query
        query = db.session.query(
            func.sum(Player_Performance.Goals).label('total_goals'),
            func.sum(Player_Performance.Assists).label('total_assists'),
            func.sum(Player_Performance.YellowCards).label('total_yellows'),
            func.sum(Player_Performance.RedCards).label('total_reds'),
            func.sum(Player_Performance.Offsides).label('total_offsides')
        ).filter(Player_Performance.PlayerID == p.PlayerID)

        # 3. IF a specific match is selected, filter by that MatchID
        if selected_match != 'all':
            query = query.filter(Player_Performance.MatchID == selected_match)

        performance = query.first()

        # 4. Build the dictionary with the "or 0" fallback
        player_stats.append({
            'jersey': p.JerseyNumber,
            'name': f"{p.FirstName} {p.LastName}",
            'goals': performance.total_goals or 0,
            'assists': performance.total_assists or 0,
            'yellows': performance.total_yellows or 0,
            'reds': performance.total_reds or 0,
            'offsides': performance.total_offsides or 0
        })

    # 5. Pass 'matches' and 'selected_match' to the HTML
    return render_template('analytics/stats.html',
                           stats=player_stats,
                           matches=all_matches,
                           selected_match=selected_match)


@app.route('/add_performance', methods=['GET', 'POST'])
def add_performance():
    if request.method == 'POST':
        # Get data from the form
        new_perf = Player_Performance(
            PlayerID=request.form['player_id'],
            Goals=request.form['goals'],
            Assists=request.form['assists'],
            YellowCards=request.form['yellows'],
            RedCards=request.form['reds'],
            Offsides=request.form['offsides'],
            MatchID=request.form['match_id']  # For now, we'll just label them all as Match 1
            # MatchID = 2  # For now, we'll just label them all as Match 1
        )

        db.session.add(new_perf)
        db.session.commit()
        return redirect(url_for('add_performance'))  # Send them back to the leaderboard

    # If GET, just show the form with the player list
    all_players = Player.query.all()
    all_matches = Match.query.order_by(Match.MatchDate.desc()).all()
    return render_template('players/add_performance.html', players=all_players, matches=all_matches)


@app.route('/log_training', methods=['GET', 'POST'])
def log_training():
    if request.method == 'POST':
        p_id = request.form.get('player_id')
        focus = request.form.get('focus')
        intensity = request.form.get('intensity')
        duration = request.form.get('duration')

        # Create the new record
        new_session = TrainingSession(
            PlayerID=p_id,
            FocusArea=focus,
            IntensityLevel=intensity,
            DurationMinutes=duration,
            SessionDate=datetime.now()  # Automatically sets today's date
        )

        db.session.add(new_session)
        db.session.commit()
        return redirect(url_for('roster'))  # Or back to dashboard

    # GET request: Show the form with a list of all players
    all_players = Player.query.all()
    return render_template('players/log_training.html', players=all_players)
