import pandas as pd
df = pd.read_csv("matches.csv")

# Q1. Load the dataset into a pandas DataFrame and show:
# • Total number of matches
print("Total numbeer of matches:",len(df))
# • Column names
print("The column name are :",df.columns.tolist())
# • First 5 rows of data
print("The first 5 rows are :",df.head())
# • Describe the data
print("The description of the data is :",df.describe())

# Q2. Which player has won the most “Player of the Match” awards in games decided on the final ball?
# (i.e., matches won by just 1 run or 1 wicket).
ball_matches= df[((df['win_by_runs'])==1) | ((df['win_by_wickets'])==1)]
print(ball_matches)

# Q3. At Wankhede Stadium, is it more common to win by batting first (runs) or by batting second
# (wickets)?
final_Won=df[(df['venue']) == 'Wankhede Stadium']
print(final_Won)

# Q4. Which team has the highest number of wins where the victory margin was greater than 50 runs? 
argin_wins = df[df['win_by_runs'] > 50]
print(argin_wins)

# Q5. How many times has the team that won the toss also set a target and won the match?
toss_wins = df[(df['toss_winner'] == df['winner']) & (df['win_by_runs'] > 0)]
print(toss_wins)

# Q6. Which of the two umpires (umpire1 or umpire2) has officiated more matches involving the
# Kolkata Knight Riders?
kkr_matches=df[df(['Kolkata Knight Riders'])] == df['umpires1'] & df['umpires2'] 
