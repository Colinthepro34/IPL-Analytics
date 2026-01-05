DB="dashboard/ipl.db"
CSV="../data/merged_ipl.csv"

if [ ! -f "$CSV" ]; then
    echo "❌ Error: $CSV not found."
    exit 1
fi

echo "🚀 Starting Assignment-Perfect IPL Analysis..."


#USE 'SED' -> Remove Header
echo "🧹 Step 1: Using 'sed' to remove CSV header..."
sed '1d' "$CSV" > temp_no_header.csv


# Clean Data (Handle Commas)
# Use awk (and handle CSVs safely without Python)
echo "🧹 Step 2: Using 'awk' to convert to pipe-delimited format..."
awk -v FPAT='([^,]*)|("[^"]+")' -v OFS='|' '{$1=$1; print}' temp_no_header.csv > cleaned_ipl.txt

# INITIALIZE DATABASE
mkdir -p dashboard
rm -f "$DB"

sqlite3 "$DB" <<EOF
CREATE TABLE ipl_stats (
    category TEXT,
    season INTEGER,
    player_team TEXT,
    stat1 REAL,
    stat2 REAL,
    stat3 REAL
);
EOF

# Use cut, sort, uniq
echo "📋 Step 3: Using 'cut', 'sort', 'uniq' to list teams..."
cut -d'|' -f28 cleaned_ipl.txt | sort | uniq > teams_list.txt

echo "📊 Step 4: Crunching Stats..."

cat cleaned_ipl.txt | awk -F'|' '{
    # Extract Year from Date (Col 20)
    season = substr($20, 1, 4)

    # BATTING (Col 5=Batsman, 8=Runs)
    bat_runs[season][$5] += $8
    bat_balls[season][$5]++ 
    
    # BOWLING (Col 7=Bowler, 10=TotalRuns, 12=IsWicket)
    bowl_runs[season][$7] += $10
    bowl_balls[season][$7]++
    if ($12 == 1 && $13 != "run out") {
        wickets[season][$7]++
    }

    # WINNER TRACKING (Col 28=Winner, 1=MatchID)
    if (!seen_match[$1]++) {
        if ($28 != "") {
            team_wins[season][$28]++
        }
    }
}
END {
    # OUTPUT RAW DATA
    
    # 1. Batting
    for (s in bat_runs) {
        for (p in bat_runs[s]) {
            print "BATTING|" s "|" p "|" bat_runs[s][p] "|" bat_balls[s][p] "|0"
        }
    }

    # 2. Bowling
    for (s in bowl_runs) {
        for (p in bowl_runs[s]) {
            w = (wickets[s][p] == "" ? 0 : wickets[s][p])
            print "BOWLING|" s "|" p "|" w "|" bowl_runs[s][p] "|" bowl_balls[s][p]
        }
    }

    # 3. Points
    for (s in team_wins) {
        for (t in team_wins[s]) {
            print "POINTS|" s "|" t "|" team_wins[s][t] "|0|0"
        }
    }
}' > raw_stats_unsorted.txt

# Use sort
echo "⚙️ Step 5: Using 'sort' to organize final data..."
sort -t'|' -k1,1 -k2,2rn -k4,4rn raw_stats_unsorted.txt > raw_stats_final.txt

# INSERT INTO DB
echo "💾 Step 6: Saving to Database..."
while IFS='|' read -r cat sea pt s1 s2 s3; do
    clean_pt=$(echo "$pt" | sed "s/'/''/g")
    sqlite3 "$DB" "INSERT INTO ipl_stats VALUES ('$cat', '$sea', '$clean_pt', $s1, $s2, $s3);"
done < raw_stats_final.txt

# Cleanup
rm temp_no_header.csv cleaned_ipl.txt teams_list.txt raw_stats_unsorted.txt raw_stats_final.txt
echo "✅ Analysis Complete! All assignment requirements met."