import sys
from blackbox import BlackBox

# global bit array - 69997 is a prime which helps with hashing
# (also specified in the assignment instruc)
filter_bit_array = [0] * 69997
NUM_HASH = 7  # using 7 hash funcs, seemed like a good balance

# these are some random primes i picked for the hash functions
# the idea is (a*x + b) % p % m gives good distribution
HASH_PARAMS = [
    (1, 2, 10007),
    (3, 5, 10009),
    (5, 7, 10037),
    (7, 11, 10039),
    #add a few more for more accuracy
    (11, 13, 10061),
    (13, 17, 10067),
    (17, 19, 10069)
]

def myhashs(s):
    """
    takes a user_id string and returns list of hash values
    need to convert string to int first - using the hexlify trick from assignment
    """
    import binascii
    user_int = int(binascii.hexlify(s.encode('utf8')), 16)
    
    result = []
    m = 69997  # length of our bit array
    
    for a, b, p in HASH_PARAMS:
        # classic hash: ((ax + b) % p) % m
        hash_val = ((a * user_int + b) % p) % m
        result.append(hash_val)
    
    return result


def check_and_add(user_id):
    """
    checks if user might exist (bloom filter check) then adds them
    returns True if we THINK they existed (could be false positive)
    returns False if definitely new
    """
    hash_vals = myhashs(user_id)
    
    # check if all positions are 1 (might have seen before)
    probably_seen = all(filter_bit_array[h] == 1 for h in hash_vals)
    
    # now set all the bits regardless
    for h in hash_vals:
        filter_bit_array[h] = 1
    
    return probably_seen


def process_batch(stream_users, seen_set):
    """
    process one batch of users
    seen_set is the ground truth of what we've actually seen
    returns: (false_positives, true_negatives) for FPR calc
    """
    fp = 0  # false positives
    tn = 0  # true negatives (correctly said "new")
    
    for user in stream_users:
        bloom_says_seen = check_and_add(user)
        actually_seen = user in seen_set
        
        if not actually_seen:
            # this is a genuinely new user
            if bloom_says_seen:
                fp += 1  # oops, bloom filter lied
            else:
                tn += 1  # correctly identified as new
        
        # add to ground truth set - think of a stream : see user 1...process then add user 1 to seen
        seen_set.add(user)
    
    return fp, tn


def main():
    input_file = sys.argv[1]
    stream_size = int(sys.argv[2])
    num_of_asks = int(sys.argv[3])
    output_file = sys.argv[4]
    
    bx = BlackBox()
    seen_set = set()  # ground truth tracking
    results = []
    
    for i in range(num_of_asks):
        stream_users = bx.ask(input_file, stream_size)
        fp, tn = process_batch(stream_users, seen_set)
        
        # FPR = FP / (FP + TN)
        # edge case: if everyone was seen before, tn + fp = 0...no division by 0
        if fp + tn == 0:
            fpr = 0.0
        else:
            fpr = fp / (fp + tn)
        
        results.append((i, fpr))
    
    # write output
    with open(output_file, 'w') as f:
        f.write("Time,FPR\n")
        for time, fpr in results:
            f.write(f"{time},{fpr}\n")


if __name__ == "__main__":
    main()