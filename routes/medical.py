from flask import render_template, request, redirect, url_for
from flask_login import login_required
from extensions import app, db
from app.models import Player, Medical_Record


@app.route('/add_medical', methods=['POST'])
def add_medical():
    # Capture data from the dropdown and form
    p_id = request.form.get('player_id')
    soreness = request.form.get('soreness')
    status = request.form.get('status')

    new_record = Medical_Record(
        PlayerID=p_id,
        MuscleSorenessScore=soreness,
        InjuryStatus=status
    )
    db.session.add(new_record)
    db.session.commit()
    return redirect(url_for('log_medical'))


@app.route('/log_medical', methods=['GET', 'POST'])
@login_required
def log_medical():
    # 1. ALWAYS fetch the players first (for the dropdown)
    preselected_id = request.args.get('p_id', type=int)
    players_list = Player.query.order_by(Player.LastName).all()

    if request.method == 'POST':
        # 2. This part ONLY runs when you click "Submit"
        p_id = request.form.get('player_id')
        soreness = request.form.get('soreness')
        status = request.form.get('status')

        new_record = Medical_Record(
            PlayerID=p_id,
            MuscleSorenessScore=soreness,
            InjuryStatus=status
        )
        db.session.add(new_record)
        db.session.commit()

        # After saving, go back to the main dashboard
        return redirect(url_for('player_detail', player_id=p_id))

    # 3. This part runs when you just WANT TO SEE the form (GET)
    # Ensure 'players' here matches your HTML loop {% for p in players %}
    return render_template('players/form.html', players=players_list)


@app.route('/edit_medical/<int:record_id>', methods=['GET', 'POST'])
def edit_medical(record_id):
    # Fetch the specific record from the database
    record = Medical_Record.query.get_or_404(record_id)

    if request.method == 'POST':
        # Update fields with the new form data
        record.MuscleSorenessScore = request.form['soreness']
        record.InjuryStatus = request.form['status']

        db.session.commit()
        # Redirect back to the player's profile page
        return redirect(url_for('player_detail', player_id=record.PlayerID))

    return render_template('players/edit_medical.html', record=record)
