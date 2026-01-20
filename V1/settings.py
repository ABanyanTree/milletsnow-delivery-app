from library import *


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///donations.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'super_secret_key'  # Change this in production
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Define the path to static/uploads
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')

# Create the directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
db = SQLAlchemy(app)