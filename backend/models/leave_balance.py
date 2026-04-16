from extensions import db


class LeaveBalance(db.Model):
    __tablename__ = "leave_balances"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    casual = db.Column(db.Integer, nullable=False, default=12)
    sick = db.Column(db.Integer, nullable=False, default=8)
    paid = db.Column(db.Integer, nullable=False, default=15)

    def to_dict(self):
        return {
            "casual": self.casual,
            "sick": self.sick,
            "paid": self.paid,
        }
