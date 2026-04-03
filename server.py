from flask import Flask,render_template,redirect,request,session
from pymongo import MongoClient
from datetime import datetime,timedelta

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["cpan"]
users = db["users"]
dockets = db["dockets"]

app = Flask(__name__)
app.secret_key = "Bsnl@1234"

@app.route('/', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        hrms = request.form['hrms']
        password = request.form['password']

        user = users.find_one({"hrms": hrms})

        if user and user['password'] == password:
            # ✅ Store in session
            session['user'] = hrms

            return redirect('/dashboard')
        else:
            return render_template("login.html", msg="Invalid credentials")

    return render_template("login.html")

   

@app.route('/register',methods=["GET","POST"])
def register():
    if request.method == "POST":
        hrms = request.form['hrms']
        password = request.form['password']

        user = users.find_one({"hrms": hrms})

        if user:
            return render_template('/register.html',msg="user already exists")
        else:
            users.insert_one({
                "hrms": hrms,
                "password": password
            })
            return render_template('/register.html',msg="user registration succesfull")
    return render_template("register.html")

@app.route('/logout',methods=["GET","POST"])
def logout():
    session.pop('user', None)
    return redirect('/')

@app.route('/dashboard',methods=["GET","POST"])
def dashboard():
    if 'user' not in session:
        return redirect('/')
        
    data = []
    query = {}
    if request.method == "POST":
        from_date = request.form.get("from_date")
        to_date = request.form.get("to_date")
        
        if from_date and to_date:
            start = datetime.strptime(from_date, "%Y-%m-%d")
            end = datetime.strptime(to_date, "%Y-%m-%d") + timedelta(days=1)

            query["created_at"] = {
                "$gte": start,
                "$lt": end   # ✅ best practice
            }

        data = list(dockets.find(query).sort("createdAt", -1))
        print(data)

        return render_template("dashboard.html", data=data)
    return render_template("dashboard.html")

@app.route('/daywise',methods=["GET","POST"])
def daywise_report():
    query={}
    data=[]
    if request.method == "POST":
        from_date = request.form.get("from_date")
        if from_date:
            start = datetime.strptime(from_date, "%Y-%m-%d")
            end = datetime.strptime(from_date, "%Y-%m-%d") + timedelta(days=1)

            query["created_at"] = {
                "$gte": start,
                "$lt": end   # ✅ best practice
            }

        data = list(dockets.find(query).sort("createdAt", -1))
        creation_dockets=[]
        operation_dockets=[]

        for row in data:
            if row.get("docket_type") == "CREATION":
                creation_dockets.append(row)
            else:
                operation_dockets.append(row)

        total_creation_services=0
        total_creation_psuedowires=0
        total_creation_lsps=0
        total_creation_dls=0
        total_creation_dockets = len(creation_dockets)
        for row in creation_dockets:
            total_creation_services += int(row.get("services", 0))
            total_creation_psuedowires += int(row.get("psuedowires", 0))
            total_creation_lsps += int(row.get("lsps", 0))
            total_creation_dls += int(row.get("dls", 0))

        creation_dockets_summary = {
            "date": from_date,
            "total_creation_dockets": total_creation_dockets,
            "total_creation_services": total_creation_services,
            "total_creation_psuedowires": total_creation_psuedowires,
            "total_creation_lsps": total_creation_lsps,
            "total_creation_dls": total_creation_dls,
        }      

        total_operation_services=0
        total_operation_psuedowires=0
        total_operation_lsps=0
        total_operation_dls=0
        total_operation_dockets = len(operation_dockets)
        for row in operation_dockets:
            total_operation_services += int(row.get("services", 0))
            total_operation_psuedowires += int(row.get("psuedowires", 0))
            total_operation_lsps += int(row.get("lsps", 0))
            total_operation_dls += int(row.get("dls", 0))  
        
        operation_dockets_summary = {
            "date": from_date,
            "total_operation_dockets": total_operation_dockets,
            "total_operation_services": total_operation_services,
            "total_operation_psuedowires": total_operation_psuedowires,
            "total_operation_lsps": total_operation_lsps,
            "total_operation_dls": total_operation_dls,
        }   

        return render_template('daywise_report.html',creation_dockets_summary=creation_dockets_summary,operation_dockets_summary=operation_dockets_summary)

    return render_template('daywise_report.html')


    


@app.route('/addrecord',methods=["GET","POST"])
def addrecord():
    if request.method == "POST":
        docket_type = request.form["docket_type"]
        docket_id = request.form["docket_id"]
        services = request.form["services"]
        psuedowires = request.form["psuedowires"]
        lsps = request.form["lsps"]
        dls = request.form["dls"]
        remarks = request.form["remarks"]
        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H:%M:%S")
        print(docket_id,docket_type,services,psuedowires,lsps,dls,remarks)
        dockets.insert_one({
            "docket_type": docket_type,
            "docket_id": docket_id,
            "services": services,
            "psuedowires": psuedowires,
            "lsps": lsps,
            "dls": dls,
            "remarks": remarks,
            "created_at": datetime.now()
            

        })
    return render_template('addrecord.html',msg="Record inserted succefully")

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)
