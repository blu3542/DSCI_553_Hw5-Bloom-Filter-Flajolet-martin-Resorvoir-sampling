import sys
from blackbox import BlackBox

# F-Martin uses more hash functions than bloom filter
# we'll group them and take median of averages (or avg of medians) -> the accurate way that solves problems w/ median + mean alone in slides
NUM_HASH = 20  # total hash functions
NUM_GROUPS = 5  # split into groups for combining estimates

# different params for each hash func
# using form (a*x + b) % p % m where m is large enough for trailing zeros
HASH_PARAMS = [
    (1, 1, 10007),
    (2, 3, 10009),
    (3, 5, 10037),
    (5, 7, 10039),
    (7, 11, 10061),
    (11, 13, 10067),
    (13, 17, 10069),
    (17, 19, 10079),
    (19, 23, 10091),
    (23, 29, 10093),
    (29, 31, 10099),
    (31, 37, 10103),
    (37, 41, 10111),
    (41, 43, 10133),
    (43, 47, 10139),
    (47, 53, 10141),
    (53, 59, 10151),
    (59, 61, 10159),
    (61, 67, 10163),
    (67, 71, 10169)
]


def myhashs(s):
    """
    convert user_id to int and apply all hash functions
    FM needs hash values to check trailing zeros
    """
    import binascii
    user_int = int(binascii.hexlify(s.encode('utf8')), 16)
    
    result = []
    m = 69997  # keeping consistent but honestly FM cares more about bit pattern
    
    for a, b, p in HASH_PARAMS:
        hash_val = ((a * user_int + b) % p) % m
        result.append(hash_val)
    
    return result


def count_trailing_zeros(n):
    """
    count trailing zeros in binary representation
    this is the R value in FM algorithm
    edge case: if n is 0, we return 0 
    """
    if n == 0:
        return 0
    
    count = 0
    #example bitwise & opeartoin 
    """
    0010
    0001

    result: 0000 -> then we compare 0001 to 001...because of right shift

    0110
    0100

    0100
    """
    #Btiwise and: compares all bits...trick = use n & 1...compares 0001 to bit rep of n....so while (n&1) only activates for last digit
    while (n & 1) == 0:  # check if last bit is 0 using the bitwise Aand operator 

        count += 1
        n >>= 1
        #shift right removes rightmost digit 
    return count


def flajolet_martin(stream_users):
    """
    run FM algorithm on a batch of users
    returns estimated unique count
    
    algo:
    1. for each hash func, track max trailing zeros (R)
    2. estimate = 2^R for each
    3. group estimates, take avg within group, then median across groups
    """
    # track max R for each hash function
    max_R = [0] * NUM_HASH
    
    for user in stream_users:
        hash_vals = myhashs(user)
        for i, h in enumerate(hash_vals):
            r = count_trailing_zeros(h)
            if r > max_R[i]:
                max_R[i] = r
    
    # compute estimates: 2^R for each hash func
    estimates = [2 ** r for r in max_R]
    
    # split into groups and combine
    # taking average within groups, then median of group averages
    group_size = NUM_HASH // NUM_GROUPS
    group_avgs = []
    
    for g in range(NUM_GROUPS):
        start = g * group_size
        end = start + group_size
        group_est = estimates[start:end]
        avg = sum(group_est) / len(group_est)
        group_avgs.append(avg)
    
    # median of averages
    group_avgs.sort()
    mid = len(group_avgs) // 2
    #even len array....middle element = 2 elements
    if len(group_avgs) % 2 == 0:
        final_estimate = (group_avgs[mid-1] + group_avgs[mid]) / 2
    else:
        final_estimate = group_avgs[mid]
    
    return int(final_estimate)


def main():
    input_file = sys.argv[1]
    stream_size = int(sys.argv[2])
    num_of_asks = int(sys.argv[3])
    output_file = sys.argv[4]
    
    bx = BlackBox()
    results = []
    
    for i in range(num_of_asks):
        stream_users = bx.ask(input_file, stream_size)
        
        # ground truth - actual unique users in this batch
        ground_truth = len(set(stream_users))
        
        # our estimate
        estimation = flajolet_martin(stream_users)
        
        results.append((i, ground_truth, estimation))
    
    # write output
    with open(output_file, 'w') as f:
        f.write("Time,Ground Truth,Estimation\n")
        for time, gt, est in results:
            f.write(f"{time},{gt},{est}\n")


if __name__ == "__main__":
    main()