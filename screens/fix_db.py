import json

def fix_polls():
    try:
        with open('data/polls.json', 'r') as f:
            polls = json.load(f)
            
        seen_ids = set()
        max_id = 0
        
        # First pass to find max useful ID and duplicates
        fixed_polls = []
        for poll in polls:
            current_id = poll['id']
            if current_id in seen_ids:
                # Duplicate! Assign new ID
                # We need to calculate a safe ID better. 
                # Let's just reindex everything to be safe? 
                # No, that breaks history.
                pass 
            else:
                seen_ids.add(current_id)
                if current_id > max_id:
                    max_id = current_id
        
        # Actually, safest way to fix duplicates is to reassign the DUPLICATE one to a new unique ID
        seen_ids = set()
        final_polls = []
        current_max = 0
        
        # Find true max first
        for p in polls:
            if p['id'] > current_max:
                current_max = p['id']
                
        for poll in polls:
            if poll['id'] in seen_ids:
                current_max += 1
                poll['id'] = current_max
                print(f"Fixed duplicate poll ID. Assigned new ID: {current_max}")
                
            seen_ids.add(poll['id'])
            final_polls.append(poll)
            
        with open('data/polls.json', 'w') as f:
            json.dump(final_polls, f, indent=2)
            
        print("Polls file fixed successfully.")
        
    except Exception as e:
        print(f"Error fixing polls: {e}")

if __name__ == "__main__":
    fix_polls()
