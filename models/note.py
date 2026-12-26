from configuration.dbconfiguration import db


class Note(db.Model):
    id = db.Column(db.Integer, primary_key= True)
    title = db.Column(db.String(100))
    content = db.Column(db.Text)
    corrected_content = db.Column(db.Text)