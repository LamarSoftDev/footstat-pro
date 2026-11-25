import os
import google.generativeai as genai
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, logout_user, login_required, LoginManager
from sqlalchemy import func
from datetime import datetime

#GEMINI CONFIGURATION FOR PROJECT
# 1. LOAD THE DOTENV FIRST
load_dotenv()

# 2. GET THE KEY FROM THE ENVIRONMENT
api_key = os.getenv("GEMINI_API_KEY")

# 3. CONFIGURE GOOGLE
if not api_key:
    print("❌ ERROR: GEMINI_API_KEY not found in environment!")
else:
    genai.configure(api_key=api_key)

model = genai.GenerativeModel("models/gemini-2.5-flash")
app = Flask(__name__)
app.secret_key ="lamar_fc_scouting_secret"
# CONFIGURATION
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root@localhost/footystat'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
@login_manager.user_loader
def load_user(user_id):
    return Manager.query.get(int(user_id))
#app route further down

#BEGINNING OF CLASS SECTION
# MODELS
class Manager(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    def get_id(self):
        return str(self.id)

class Player(db.Model):
    __tablename__ = 'Player'
    PlayerID = db.Column(db.Integer, primary_key=True)
    FirstName = db.Column(db.String(50))
    LastName = db.Column(db.String(50))
    Position = db.Column(db.String(20))
    JerseyNumber = db.Column(db.Integer)
    FitnessLevel = db.Column(db.Integer)
    TeamID = db.Column(db.Integer, db.ForeignKey('Team.TeamID'))
    Availability = db.Column(db.String(20), default='Active')


class Team(db.Model):
    __tablename__ = 'Team'
    TeamID = db.Column(db.Integer, primary_key=True)
    TeamName = db.Column(db.String(100), nullable=False)
    Division = db.Column(db.String(50))
    HomeStadium = db.Column(db.String(100))
    players = db.relationship('Player', backref='team', lazy=True)

class TrainingSession(db.Model):
    __tablename__ = 'Training_Session'
    SessionID = db.Column(db.Integer, primary_key=True)
    PlayerID = db.Column(db.Integer, db.ForeignKey('Player.PlayerID'))
    SessionDate = db.Column(db.DateTime)
    FocusArea = db.Column(db.String(50))
    IntensityLevel = db.Column(db.Integer)
    DurationMinutes = db.Column(db.Integer)

class Medical_Record(db.Model):
    __tablename__ = 'Medical_Record'
    RecordID = db.Column(db.Integer, primary_key=True)
    PlayerID = db.Column(db.Integer, db.ForeignKey('Player.PlayerID'))
    MuscleSorenessScore = db.Column(db.Integer)
    InjuryStatus = db.Column(db.String(100))

class Player_Performance(db.Model):
    __tablename__ = 'Player_Performance'
    PerformanceID = db.Column(db.Integer, primary_key=True)
    PlayerID = db.Column(db.Integer, db.ForeignKey('Player.PlayerID'))
    MatchID = db.Column(db.Integer)
    Goals = db.Column(db.Integer, default=0)
    Assists = db.Column(db.Integer, default=0)
    YellowCards = db.Column(db.Integer, default = 0)
    RedCards = db.Column(db.Integer, default = 0)
    Offsides = db.Column(db.Integer, default = 0)
    MinutesPlayed = db.Column(db.Integer)


    # This links it back to the Player class
    player = db.relationship('Player', backref=db.backref('performances', lazy=True))

class Match(db.Model):
    __tablename__ = 'Match'  # Must match the table name in phpMyAdmin
    MatchID = db.Column(db.Integer, primary_key=True)
    MatchDate = db.Column(db.Date)
    Opponent = db.Column(db.String(100))
    Location = db.Column(db.String(100))
    Result = db.Column(db.String(50))

#END OF CLASS SECTION

#BEGINNING OF ROUTE SECTION
# ROUTES (All routes must be outside and ABOVE the if __name__ block)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = Manager.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user)
            return redirect(url_for('index'))
        else:
            return "Invalid username or password"
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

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
    return render_template('stats.html',
                           stats=player_stats,
                           matches=all_matches,
                           selected_match=selected_match)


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
    return render_template('ai_selection.html',
                           title=f"Tactical Plan vs {opponent}",
                           report=response.text,
                           players=all_players)  # <--- THIS is what the HTML is missing!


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
            #MatchID = 2  # For now, we'll just label them all as Match 1

        )

        db.session.add(new_perf)
        db.session.commit()
        return redirect(url_for('add_performance'))  # Send them back to the leaderboard

    # If GET, just show the form with the player list
    all_players = Player.query.all()
    all_matches = Match.query.order_by(Match.MatchDate.desc()).all()
    return render_template('add_performance.html', players=all_players, matches=all_matches)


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
    return render_template('form.html', players=players_list)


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

    return render_template('add_team.html')

#@app.route('/roster')
#def roster():
#    # Fetch all players and their associated team info
#    all_players = Player.query.all()
#    return render_template('roster.html', players=all_players)
@app.route('/roster')
def roster():
    players = Player.query.all()
    search_query=request.args.get('search')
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

    return render_template('roster.html', players=players)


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
    return render_template('player_detail.html',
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
    return render_template('log_training.html', players=all_players)
# THE START SIGN (Must be at the very bottom of the file)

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

    return render_template('edit_medical.html', record=record)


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
    return render_template('ai_results.html',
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
    return render_template('ai_report.html', player=player, report=response.text)

#END OF ROUTES SECTION

if __name__ == '__main__':
   #app.run(host = '0.0.0.0', port = 5000, debug=True)
    app.run(debug=True)
