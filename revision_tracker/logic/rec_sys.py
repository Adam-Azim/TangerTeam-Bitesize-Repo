# RECOMMENDATION SYSTEM

#Import Statements
import sqlite3
from pathlib import Path

# Define Path
DB_PATH = Path(__file__).resolve().parent.parent/"data"/"revision.db"

# Grade Boundaries
grading_system = {
    'A': range(80, 101), 
    'B': range(70, 81), 
    'C': range(60, 71), 
    'D': range(50, 61),
    'F': range(0, 51)
    }

# Get Weight Function
def get_weight(l_id, t_id):
    """Used to get the weight of a specific topic for a learner based on their confidence level and their quiz scores.
    
    Args:
        l_id-The learners ID in the database.
        t_id-The Topics ID in the database.
     Returns:
        Calculations for weight number (points) for the revision recommendation system.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    global c
    c = conn.cursor()

    c.execute(f'SELECT ConfidencePoints FROM confidence WHERE LearnerID = "{l_id}" AND TopicID = "{t_id}"')
    confidence = c.fetchall()
    
    c.execute(f'SELECT Score FROM quiz_results WHERE LearnerID = "{l_id}" AND TopicID = "{t_id}"')
    score = c.fetchall()
    
    return int((confidence[0][0] + (score[0][0]*2))/3)
    conn.close()

# Get Topic Function
def get_topic(t_id):
    """Used to get the name of a topic from its topic ID in the database.
    
    Args:
        t_id-The Topics ID in the database.
     Returns:
        Name of topic in the database.
    """    
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    global c
    c = conn.cursor()

    c.execute(f'SELECT Topic FROM topics WHERE TopidID = "{t_id}"')
    return c.fetchall()
    conn.close()

# Get Weight Low Function
def get_weight_low(l_id):
    """Used to get the topic that has the lowest weight number done by a learner with the given learner id.
    
    Args:
        l_id-The learners ID in the database.
     Returns:
        TopicID of the weakest topic of the learner.
    """  
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    global c
    c = conn.cursor()

    c.execute(f'SELECT TopicID FROM confidence WHERE LearnerID = "{l_id}"')
    broken_t_ids = c.fetchall()
    
    #fix broken_t_ids into a normal list
    t_ids = []
    for i in range(len(broken_t_ids)):
        t_ids.append(broken_t_ids[i][0])
    #
    
    t_scores = []
    for i in range(len(t_ids)):
        v = get_weight(l_id, t_ids[i])
        t_scores.append(v)
    
    for i in range(len(t_scores)):
        if t_scores[i] == min(t_scores):
            return t_ids[i]

    conn.close()
