This lab demonstrates homomorphic encryption using the Paillier scheme. A client encrypts employee bonus data and sends only ciphertexts to the server. The server sums the encrypted bonuses without ever seeing the plaintext. The client then decrypts the result to verify correctness.

**How to Run**

-- Open assignment4_homomorphic_encryption.ipynb in Jupyter Notebook or Google Collab

-- Run all cells sequentially.

**What to Expect**

--A table of employee bonuses in cents and USD.

--Encrypted bonus values (ciphertexts).

--Server-side homomorphic sum and decrypted total matching the plain total.

--A plot showing individual bonuses and what the server can/cannot see (bonus_analysis.png).

-- A short hyperscalar writeup linking this workflow to real-world cloud services like Azure SEAL / Confidential Computing.