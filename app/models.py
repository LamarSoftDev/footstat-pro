from flask_login import UserMixin
from extensions import db


# BEGINNING OF CLASS SECTION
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
    YellowCards = db.Column(db.Integer, default=0)
    RedCards = db.Column(db.Integer, default=0)
    Offsides = db.Column(db.Integer, default=0)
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
# END OF CLASS SECTION
