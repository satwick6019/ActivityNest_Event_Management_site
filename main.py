from flask import Flask, render_template, redirect, url_for, session, flash
from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField, SelectField
from wtforms.validators import DataRequired,Email,ValidationError
import bcrypt
from flask_mysqldb import MySQL

app = Flask(__name__)

app.config['MYSQL_HOST']='localhost'
app.config['MYSQL_USER']='root'
app.config['MYSQL_PASSWORD']=''
app.config['MYSQL_DB']='mydatabase'
app.secret_key = 'your_secret_key_here'
mysql = MySQL(app)

class RegisterForm(FlaskForm):
    name= StringField("name", validators=[DataRequired()])
    email= StringField("email", validators=[DataRequired(),Email()])
    password= PasswordField("password", validators=[DataRequired()])
    # approved= StringField("approved", validators=[DataRequired()])
    submit= SubmitField("submit")

    def validate_email(self, field):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (field.data,))
        user = cursor.fetchone()
        cursor.close()
    
        if user:
            raise ValidationError("Email Already Taken",'danger')

class LoginForm(FlaskForm):
    email= StringField("email", validators=[DataRequired(),Email()])
    password= PasswordField("password", validators=[DataRequired()])
    submit= SubmitField("submit")


class eventForm(FlaskForm):
    clubname= StringField("clubname", validators=[DataRequired()])
    eventname= StringField("eventname", validators=[DataRequired()])
    eventdate= StringField("eventdate", validators=[DataRequired()])
    eventtype= SelectField("eventtype",choices=[  # Using SelectField here
        ('', 'Select activity type'),  # Default empty option
        ('Sports', 'Sports'),
        ('Coding', 'Coding'),
        ('Literature', 'Literature'),
        ('Dance', 'Dance'),
        ('Singing', 'Singing')
    ], validators=[DataRequired()])
    googleformlink= StringField("googleformlink", validators=[DataRequired()])
    submit= SubmitField("submit")

  


@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/signin', methods=['GET','POST'])
def signin():
    form= LoginForm()
    if form.validate_on_submit():
        email= form.email.data
        password= form.password.data

        cursor= mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        cursor.close()
        # if user and bcrypt.checkpw(password.encode('utf-8'),user[3].encode('utf-8')):
        #     session['user_id']= user[0]
            
        #     return redirect(url_for('postlogin'))
        # else:
        #     flash("Login Failed. Please check your email and password")
        #     return redirect(url_for('signin'))
        if user:
            # Check if the user is approved (approved = 1) - 'approved' is at index 4
            if user[4] == 1:  # approved column is at index 4
                # Check if the password matches - 'password' is at index 3
                if bcrypt.checkpw(password.encode('utf-8'), user[3].encode('utf-8')):  # password is at index 3
                    session['user_id'] = user[0]  # 'id' is at index 0
                    return redirect(url_for('postlogin'))
                else:
                    flash("Login Failed. Incorrect password", 'danger')
            else:
                flash("Your account is not approved yet, Ask Admin(8103846470) for the approval", 'danger')
        else:
            flash("Login Failed. Please check your email and password", 'danger')

        return redirect(url_for('signin'))

        
    return render_template('signin.html', form=form)

@app.route('/signup', methods=['GET','POST'])
def signup():
    form= RegisterForm()
    if form.validate_on_submit():
        name= form.name.data
        email= form.email.data
        password= form.password.data

        hashed_password =  bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())

        cursor= mysql.connection.cursor()
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, hashed_password))

        mysql.connection.commit()
        cursor.close()

        return redirect(url_for('signin'))




    return render_template('signup.html', form=form)

@app.route('/postlogin', methods=['GET','POST'])
def postlogin():
    form= eventForm()
    if form.validate_on_submit():
        clubname= form.clubname.data
        eventname= form.eventname.data
        eventdate= form.eventdate.data
        eventtype= form.eventtype.data
        googleformlink= form.googleformlink.data

        cursor= mysql.connection.cursor()
        cursor.execute("INSERT INTO events (clubname,eventname,eventdate,eventtype,googleformlink) VALUES (%s,%s,%s,%s,%s)", (clubname,eventname,eventdate,eventtype,googleformlink,))

        mysql.connection.commit()
        cursor.close()
        flash('Event Uploaded Successfully!', 'success')

        return redirect(url_for('postlogin'))

    return render_template('postlogin.html', form=form, success_message="Inserted Successfully")


    
    #return render_template('postlogin.html',form=form)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/getstarted')
def getstarted():
    return render_template('getstarted.html')

@app.route('/logout')
def logout():
    session.pop('user_id',None)
    flash("***you have been logged out successfully***")
    return redirect(url_for('signin'))

@app.route('/sports')
def sports():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM events WHERE eventtype = 'Sports' ORDER BY eventdate ASC")
    events = cursor.fetchall()
    cursor.close()
    return render_template('sports.html', events=events)
    # return render_template('sports.html')

@app.route('/coding')
def coding():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM events WHERE eventtype = 'Coding' ORDER BY eventdate ASC")
    events = cursor.fetchall()
    cursor.close()
    return render_template('coding.html', events=events)
    # return render_template('coding.html')

@app.route('/literature')
def literature():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM events WHERE eventtype = 'Literature'ORDER BY eventdate ASC")
    events = cursor.fetchall()
    cursor.close()
    return render_template('literature.html', events=events)
    # return render_template('literature.html')

@app.route('/dance')
def dance():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM events WHERE eventtype = 'Dance' ORDER BY eventdate ASC")
    events = cursor.fetchall()
    cursor.close()
    return render_template('dance.html', events=events)
    # return render_template('dance.html')

@app.route('/singing')
def singing():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM events WHERE eventtype = 'Singing' ORDER BY eventdate ASC")
    events = cursor.fetchall()
    cursor.close()
    return render_template('singing.html', events=events)
    # return render_template('singing.html')



if __name__ == '__main__':
    app.run(debug=True)
