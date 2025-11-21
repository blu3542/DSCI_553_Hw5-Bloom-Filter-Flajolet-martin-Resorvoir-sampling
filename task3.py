import sys
import random
from blackbox import BlackBox

"""
Instructions:  this task, we assume that the memory can only save 100 users, so we need to use the fixed size
sampling method to only keep part of the users as a sample in the streaming. When the streaming of the
users comes, for the first 100 users, you can directly save them in a list. After that, for the nth (n starts
from 101) user in the whole sequence of users, you will keep the nth user with the probability of 100/n,
otherwise discard it. If you keep the nth user, you need to randomly pick one in the list to be replaced.
"""

def main():
    input_file = sys.argv[1]
    stream_size = int(sys.argv[2])
    num_of_asks = int(sys.argv[3])
    output_file = sys.argv[4]
    
    # IMPORTANT: seed must be set here in main, exactly as assignment says
    random.seed(553)
    
    bx = BlackBox()
    reservoir = []  # our sample of size 100
    n = 0  # global counter - sequence number of users seen so far
    
    results = []
    
    for _ in range(num_of_asks):
        stream_users = bx.ask(input_file, stream_size)
        
        #okay not to check for duplicates in resorvoir...we want sample to reflect distribution of population
        
        for user in stream_users:
            n += 1  # 1-indexed sequence number
            
            if n <= 100:
                # first 100 users go directly into reservoir
                reservoir.append(user)
            else:
                # reservoir sampling: keep with prob 100/n
                # assignment says use random.random() and check if < s/n
                prob = random.random()
                if prob < 100 / n:
                    # accept this user - need to pick index to replace
                    # use random.randint with appropriate bounds
                    # randint(0, 99) gives us index 0-99 inclusive
                    idx = random.randint(0, 99)
                    reservoir[idx] = user
        
        # after processing each batch of 100, output current state
        #0 ->1th user.... 20 ->21st user...so on
        # format: seqnum, reservoir[0], reservoir[20], reservoir[40], reservoir[60], reservoir[80]
        results.append((n, reservoir[0], reservoir[20], reservoir[40], reservoir[60], reservoir[80]))
    
    # write output
    with open(output_file, 'w') as f:
        f.write("seqnum,0_id,20_id,40_id,60_id,80_id\n")
        for seq, r0, r20, r40, r60, r80 in results:
            f.write(f"{seq},{r0},{r20},{r40},{r60},{r80}\n")


if __name__ == "__main__":
    main()