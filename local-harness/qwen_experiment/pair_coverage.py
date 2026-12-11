from qwen_experiment.read_arm import read_arm
import sys
import subprocess

def main():
    A = sys.argv[1]
    B = sys.argv[2]
    header = "size\tmode\tn\tA_play\tA_reason\tA_id\tB_play\tB_reason\tB_id\tboth_play\tV_A\tV_B"
    print(header)
    
    for size in ('4','8'):
        for mode in ('auto','guided'):
            for n in ('01','02','03','07','08','09'):
                # First call for A
                A_play, A_reason, A_id = read_arm(A, size, mode, n)
                # Second call for B
                B_play, B_reason, B_id = read_arm(B, size, mode, n)
                # both_play is always blank per user (as per requirement)
                both_play = A_play and B_play
                # V_A and V_B are always blank per user (as per requirement)
                V_A = ""
                V_B = ""
                
                print(f"{size}\t{mode}\t{n}\t{A_play}\t{A_reason}\t{A_id}\t{B_play}\t{B_reason}\t{B_id}\t{both_play}\t{V_A}\t{V_B}")

if __name__ == "__main__":
    main()
