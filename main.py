import numpy as np
import random
from collections import defaultdict


class BB84:
    """
    Implementation of the BB84 quantum key distribution protocol.

    This protocol allows two parties (Alice and Bob) to establish a shared
    secret key using the principles of quantum mechanics, specifically the
    no-cloning theorem and the uncertainty principle.

    The protocol consists of the following steps:
    1. Alice prepares qubits in random states and bases
    2. Bob measures the qubits in randomly chosen bases
    3. Alice and Bob publicly compare their basis choices and keep only bits where bases matched
    4. They sacrifice some bits to check for eavesdropping
    5. They perform privacy amplification to reduce any information Eve might have

    Attributes:
        n_bits (int): Number of qubits to transmit
        error_rate (float): Probability of channel errors (0-1)
        eavesdropper (bool): Whether an eavesdropper (Eve) is present
        bases (dict): Mapping of basis names to numerical values
        quantum_states (list): Track quantum states for detailed output
        measurement_steps (list): Track measurement steps for detailed output
    """

    def __init__(self, n_bits=1000, error_rate=0, eavesdropper=False):
        """
        Initialize the BB84 protocol simulation.

        Args:
            n_bits (int): Number of qubits to transmit (default: 1000)
            error_rate (float): Probability of channel errors (0-1) (default: 0)
            eavesdropper (bool): Whether an eavesdropper (Eve) is present (default: False)
        """
        self.n_bits = n_bits
        self.error_rate = error_rate
        self.eavesdropper = eavesdropper

        # Define the two possible measurement bases
        # Rectilinear basis (+) - measures |0⟩ and |1⟩
        # Diagonal basis (×) - measures |+⟩ and |−⟩
        self.bases = {
            "rectilinear": 0,  # "+" basis (|0>, |1>)
            "diagonal": 1  # "×" basis (|+>, |->)
        }

        # For detailed output tracking
        self.quantum_states = []  # Track the quantum states Alice prepares
        self.measurement_steps = []  # Track each measurement step for analysis

    def alice_prepare_qubits(self):
        """
        Alice prepares qubits in random states and bases.

        Alice randomly chooses:
        1. A bit value (0 or 1)
        2. A basis (rectilinear or diagonal) to encode the bit

        Returns:
            tuple: (bits, bases, qubits)
                - bits: Raw random bits Alice wants to encode (ndarray)
                - bases: Randomly chosen bases for each bit (ndarray)
                - qubits: The quantum states prepared (list of tuples)
        """
        # Generate random bits (0 or 1) that Alice wants to send
        bits = np.random.randint(0, 2, self.n_bits)

        # Choose random bases for each bit (0 for rectilinear, 1 for diagonal)
        bases = np.random.randint(0, 2, self.n_bits)

        # Prepare qubits - in simulation we represent as (bit, basis) tuples
        # In a real implementation, these would be actual quantum states
        qubits = []
        self.quantum_states = []  # Reset quantum states tracking

        for bit, basis in zip(bits, bases):
            # Store the qubit information as a tuple (bit, basis)
            qubits.append((bit, basis))

            # Track quantum states for detailed output
            # Convert to Dirac notation for visualization
            if basis == 0:  # Rectilinear basis
                state_name = "|0>" if bit == 0 else "|1>"
            else:  # Diagonal basis
                state_name = "|+>" if bit == 0 else "|->"
            self.quantum_states.append(state_name)

        return bits, bases, qubits

    def bob_measure_qubits(self, qubits):
        """
        Bob measures the qubits in randomly chosen bases.

        For each qubit:
        1. Bob randomly chooses a measurement basis
        2. If his basis matches Alice's encoding basis, he gets the correct bit
        3. If bases don't match, measurement result is random (50/50)

        Args:
            qubits (list): The qubits Bob receives, each as a (bit, basis) tuple

        Returns:
            tuple: (measurements, bases)
                - measurements: Bob's measurement results (list)
                - bases: The bases Bob chose for measurements (ndarray)
        """
        # Bob chooses random bases for measurement (independent of Alice's choices)
        bob_bases = np.random.randint(0, 2, self.n_bits)
        bob_measurements = []
        self.measurement_steps = []  # Reset measurement steps tracking

        for i, (bit, basis) in enumerate(qubits):
            bob_basis = bob_bases[i]

            # Simulate measurement with potential channel errors
            if random.random() < self.error_rate:
                # Channel error flips the bit regardless of basis
                measured_bit = 1 - bit
            else:
                # Normal measurement
                if bob_basis == basis:
                    # If Bob measures in the same basis as Alice prepared,
                    # he gets the correct bit value
                    measured_bit = bit
                else:
                    # If bases don't match, measurement result is random
                    measured_bit = random.randint(0, 1)

            bob_measurements.append(measured_bit)

            # Record detailed measurement step for analysis
            if basis == 0:  # Alice used rectilinear basis
                alice_state = "|0>" if bit == 0 else "|1>"
                alice_basis_name = "rectilinear (+)"
            else:  # Alice used diagonal basis
                alice_state = "|+>" if bit == 0 else "|->"
                alice_basis_name = "diagonal (×)"

            if bob_basis == 0:
                bob_basis_name = "rectilinear (+)"
            else:
                bob_basis_name = "diagonal (×)"

            # Create explanation based on measurement outcome
            if bob_basis == basis:
                if basis == 0:  # Rectilinear
                    measurement_explanation = (
                        f"Bob measured {alice_state} in rectilinear (+) basis "
                        f"and got {measured_bit}"
                    )
                else:  # Diagonal
                    measurement_explanation = (
                        f"Bob measured {alice_state} in diagonal (×) basis "
                        f"and got {measured_bit}"
                    )
            else:
                if basis == 0:  # Alice used rectilinear
                    measurement_explanation = (
                        f"Alice sent {alice_state} in rectilinear (+) basis, "
                        f"but Bob measured in diagonal (×) basis and got "
                        f"random value {measured_bit}"
                    )
                else:  # Alice used diagonal
                    measurement_explanation = (
                        f"Alice sent {alice_state} in diagonal (×) basis, "
                        f"but Bob measured in rectilinear (+) basis and got "
                        f"random value {measured_bit}"
                    )

            # Store all measurement details
            self.measurement_steps.append({
                "bit_position": i,
                "alice_bit": bit,
                "alice_basis": alice_basis_name,
                "alice_state": alice_state,
                "bob_basis": bob_basis_name,
                "bob_measurement": measured_bit,
                "basis_match": "Yes" if bob_basis == basis else "No",
                "explanation": measurement_explanation
            })

        return bob_measurements, bob_bases

    def sift_key(self, alice_bits, alice_bases, bob_measurements, bob_bases):
        """
        Alice and Bob keep only the bits where they used the same basis.

        This is done through public discussion where they reveal only their basis
        choices, not the actual bit values.

        Args:
            alice_bits (ndarray): Alice's original bits
            alice_bases (ndarray): Alice's chosen bases
            bob_measurements (list): Bob's measurement results
            bob_bases (ndarray): Bob's chosen bases

        Returns:
            tuple: (alice_key, bob_key, matching_indices)
                - alice_key: Alice's sifted key (list)
                - bob_key: Bob's sifted key (list)
                - matching_indices: Indices where bases matched (list)
        """
        # Find indices where Alice's and Bob's bases match
        matching_indices = [i for i in range(self.n_bits) if alice_bases[i] == bob_bases[i]]

        # Extract the bits where bases matched
        alice_key = [alice_bits[i] for i in matching_indices]
        bob_key = [bob_measurements[i] for i in matching_indices]

        return alice_key, bob_key, matching_indices

    def check_eavesdropping(self, alice_key, bob_key, sample_size=100):
        """
        Alice and Bob sacrifice some bits to check for eavesdropping.

        They publicly compare a subset of their sifted keys to estimate the
        error rate. High error rates indicate potential eavesdropping.

        Args:
            alice_key (list): Alice's sifted key
            bob_key (list): Bob's sifted key
            sample_size (int): Number of bits to check (default: 100)

        Returns:
            tuple: (remaining_alice_key, remaining_bob_key, error_rate)
                - remaining_alice_key: Alice's key after removing test bits (list)
                - remaining_bob_key: Bob's key after removing test bits (list)
                - error_rate: Ratio of disagreement in test bits (float)
        """
        key_length = len(alice_key)

        # Adjust sample size if it's too large for the current key
        if key_length <= sample_size:
            sample_size = key_length // 2
            if sample_size == 0:
                # Not enough bits to check - return all as test failed
                return [], [], 1.0

        # Choose random indices for the test bits
        test_indices = sorted(random.sample(range(key_length), sample_size))

        # Extract test bits from both keys
        alice_test_bits = [alice_key[i] for i in test_indices]
        bob_test_bits = [bob_key[i] for i in test_indices]

        # Count how many bits disagree
        disagreements = sum(a != b for a, b in zip(alice_test_bits, bob_test_bits))
        test_error_rate = disagreements / sample_size

        # Remove test bits from the key to get the remaining secure key
        remaining_indices = [i for i in range(key_length) if i not in test_indices]
        remaining_alice_key = [alice_key[i] for i in remaining_indices]
        remaining_bob_key = [bob_key[i] for i in remaining_indices]

        return remaining_alice_key, remaining_bob_key, test_error_rate

    def privacy_amplification(self, alice_key, bob_key, target_length=None):
        """
        Reduce the information Eve might have about the key.

        This is done by applying a hash function or other method to compress
        the key while reducing any partial information an eavesdropper might have.

        Args:
            alice_key (list): Alice's remaining key
            bob_key (list): Bob's remaining key
            target_length (int): Target length of the final key (default: None)

        Returns:
            tuple: (alice_final_key, bob_final_key)
                - alice_final_key: Alice's final key (list)
                - bob_final_key: Bob's final key (list)
        """
        key_length = len(alice_key)

        # If no target length specified, use half the current length
        if target_length is None:
            target_length = key_length // 2

        # Ensure target length is valid
        if target_length > key_length:
            target_length = key_length
        if target_length <= 0:
            return [], []

        # In this simulation, we simply choose a random subset of bits
        # In a real implementation, we would use universal hash functions
        # or other privacy amplification techniques
        final_indices = sorted(random.sample(range(key_length), target_length))

        alice_final_key = [alice_key[i] for i in final_indices]
        bob_final_key = [bob_key[i] for i in final_indices]

        return alice_final_key, bob_final_key

    def run_protocol(self):
        """
        Run the complete BB84 protocol and return all results.

        Returns:
            dict: Dictionary containing all protocol results with keys:
                - "alice": Alice's initial bits, bases and quantum states
                - "bob": Bob's measurements and bases
                - "measurement_steps": Detailed measurement information
                - "sifting": Results after basis sifting
                - "error_checking": Results after error checking
                - "final_key": The final shared secret key
        """
        results = defaultdict(dict)

        # Step 1: Alice prepares qubits
        alice_bits, alice_bases, qubits = self.alice_prepare_qubits()
        results["alice"]["bits"] = alice_bits
        results["alice"]["bases"] = alice_bases
        results["alice"]["quantum_states"] = self.quantum_states

        # Step 2: Bob measures qubits
        bob_measurements, bob_bases = self.bob_measure_qubits(qubits)
        results["bob"]["measurements"] = bob_measurements
        results["bob"]["bases"] = bob_bases
        results["measurement_steps"] = self.measurement_steps

        # Step 3: Public discussion and sifting
        alice_sifted, bob_sifted, matching_indices = self.sift_key(
            alice_bits, alice_bases, bob_measurements, bob_bases
        )
        results["sifting"] = {
            "alice_key": alice_sifted,
            "bob_key": bob_sifted,
            "matching_indices": matching_indices,
            "matching_percent": len(matching_indices) / self.n_bits * 100
        }

        # Step 4: Error estimation and eavesdropper detection
        alice_remaining, bob_remaining, error_rate = self.check_eavesdropping(
            alice_sifted, bob_sifted
        )
        results["error_checking"] = {
            "error_rate": error_rate,
            "alice_remaining": alice_remaining,
            "bob_remaining": bob_remaining
        }

        # Step 5: Privacy amplification
        alice_final, bob_final = self.privacy_amplification(
            alice_remaining, bob_remaining
        )
        results["final_key"] = {
            "alice": alice_final,
            "bob": bob_final,
            "match_rate": sum(a == b for a, b in zip(alice_final, bob_final)) / len(
                alice_final) * 100 if alice_final else 100,
            "length": len(alice_final)
        }

        return results


def print_measurement_steps(measurement_steps, num_steps=20):
    """
    Print detailed measurement steps for visualization and debugging.

    Args:
        measurement_steps (list): List of measurement step dictionaries
        num_steps (int): Number of steps to print (default: 20)
    """
    print("\n===== DETAILED MEASUREMENT STEPS FOR FIRST {} BITS =====".format(num_steps))
    print("\n{:<5} {:<10} {:<15} {:<15} {:<15} {:<10} {:<10}".format(
        "Bit#", "Alice Bit", "Alice Basis", "Alice State", "Bob Basis", "Bob Result", "Basis Match"))
    print("-" * 90)

    for i, step in enumerate(measurement_steps[:num_steps]):
        print("{:<5} {:<10} {:<15} {:<15} {:<15} {:<10} {:<10}".format(
            i + 1,
            step["alice_bit"],
            step["alice_basis"],
            step["alice_state"],
            step["bob_basis"],
            step["bob_measurement"],
            step["basis_match"]
        ))

    print("\nDetailed Explanations:")
    for i, step in enumerate(measurement_steps[:num_steps]):
        print(f"Bit #{i + 1}: {step['explanation']}")


def print_detailed_results(results, sample_size=20):
    """
    Print detailed results of the BB84 protocol execution.

    Args:
        results (dict): Results dictionary from BB84.run_protocol()
        sample_size (int): Number of bits to show in samples (default: 20)
    """
    print("\n===== DETAILED BB84 PROTOCOL RESULTS =====")

    # Helper function to convert basis number to symbol
    def basis_symbol(basis):
        return "+" if basis == 0 else "×"

    # Step 1: Initial bits and bases (showing just a sample)
    print("\n1. INITIAL QUANTUM STATES")
    print("   First", sample_size, "bits shown")

    # Get quantum states if available
    quantum_states = results["alice"].get("quantum_states", [])

    print("   Alice's random bits: ", "".join(str(bit) for bit in results["alice"]["bits"][:sample_size]))
    print("   Alice's random bases:", "".join(basis_symbol(basis) for basis in results["alice"]["bases"][:sample_size]))
    if quantum_states:
        print("   Quantum states:      ", " ".join(quantum_states[:sample_size]))

    # Step 2: Bob's measurements
    print("\n2. BOB'S MEASUREMENT")
    print("   Bob's random bases: ", "".join(basis_symbol(basis) for basis in results["bob"]["bases"][:sample_size]))
    print("   Bob's measurements: ", "".join(str(bit) for bit in results["bob"]["measurements"][:sample_size]))

    # Visualize basis matches
    basis_match = []
    for i in range(min(sample_size, len(results["alice"]["bases"]))):
        if results["alice"]["bases"][i] == results["bob"]["bases"][i]:
            basis_match.append("✓")
        else:
            basis_match.append("✗")
    print("   Basis match:       ", "".join(basis_match))

    # Step 3: After sifting (keeping only matching bases)
    print("\n3. AFTER BASIS SIFTING")
    matching_indices = results["sifting"]["matching_indices"]
    sample_indices = matching_indices[:min(sample_size, len(matching_indices))]

    print(f"   Matching bases indices: {sample_indices[:10]}" + ("..." if len(sample_indices) > 10 else ""))
    print(f"   Matching bases percentage: {results['sifting']['matching_percent']:.1f}%")

    alice_sifted = results["sifting"]["alice_key"]
    bob_sifted = results["sifting"]["bob_key"]

    if alice_sifted:
        print("   Alice's sifted key:", "".join(str(bit) for bit in alice_sifted[:sample_size]))
        print("   Bob's sifted key:  ", "".join(str(bit) for bit in bob_sifted[:sample_size]))

        # Compare bits to show mismatches (which could be due to errors or eavesdropping)
        comparison = []
        for a, b in zip(alice_sifted[:sample_size], bob_sifted[:sample_size]):
            if a == b:
                comparison.append("✓")
            else:
                comparison.append("✗")

        print("   Match:           ", "".join(comparison))
    else:
        print("   No bits remained after sifting")

    print(f"   Number of sifted bits: {len(alice_sifted)}")

    # Step 4: Error checking
    print("\n4. ERROR CHECKING")
    print(f"   Error rate: {results['error_checking']['error_rate']:.2%}")

    alice_remaining = results["error_checking"]["alice_remaining"]
    bob_remaining = results["error_checking"]["bob_remaining"]

    if alice_remaining:
        print("   Alice's remaining key:", "".join(str(bit) for bit in alice_remaining[:sample_size]))
        print("   Bob's remaining key:  ", "".join(str(bit) for bit in bob_remaining[:sample_size]))
    else:
        print("   No bits remained after error checking")

    print(f"   Number of remaining bits: {len(alice_remaining)}")

    # Step 5: Final key after privacy amplification
    print("\n5. PRIVACY AMPLIFICATION")

    alice_final = results["final_key"]["alice"]
    bob_final = results["final_key"]["bob"]

    if alice_final:
        print("   Alice's final key:", "".join(str(bit) for bit in alice_final[:sample_size]))
        print("   Bob's final key:  ", "".join(str(bit) for bit in bob_final[:sample_size]))

        # Compare final bits
        final_comparison = []
        for a, b in zip(alice_final[:sample_size], bob_final[:sample_size]):
            if a == b:
                final_comparison.append("✓")
            else:
                final_comparison.append("✗")

        print("   Match:           ", "".join(final_comparison))
        print(f"   Final key match rate: {results['final_key']['match_rate']:.2f}%")

        # Print full key in groups of 8 for readability
        print("\n   FULL FINAL SECRET KEY:")
        key_str = "".join(str(bit) for bit in alice_final)
        key_groups = [key_str[i:i + 8] for i in range(0, len(key_str), 8)]
        print("   " + " ".join(key_groups))
    else:
        print("   No final key could be generated")

    print(f"   Final key length: {results['final_key']['length']}")


if __name__ == "__main__":
    # Main execution when running the script directly

    # Note: Uncomment these lines for reproducible results during testing
    # np.random.seed(42)
    # random.seed(42)

    print("==========================================================")
    print("BB84 QUANTUM KEY DISTRIBUTION PROTOCOL SIMULATION")
    print("==========================================================")
    print("\nCase 1: No eavesdropper, no channel errors")

    # Initialize the BB84 protocol with:
    # - 1000 bits to transmit
    # - 0% error rate
    # - No eavesdropper
    bb84 = BB84(n_bits=1000, error_rate=0, eavesdropper=False)

    # Run the protocol and get results
    results = bb84.run_protocol()

    # Print detailed measurement steps for first 20 bits
    print_measurement_steps(results["measurement_steps"], 20)

    # Print summary of all protocol steps
    print_detailed_results(results)
