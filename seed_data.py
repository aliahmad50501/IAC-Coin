"""
Seed Data Script for Doctor Token Platform
Founder: Ali Ahmed | Copyright © 2026 Doctor Token
Populates genesis nodes, protocol smart contract addresses, and sample mining blocks.
"""

from database import init_db, register_user, record_mined_block, get_db, PRANTHY_ADDRESS, VIOLET_ADDRESS, FOUNDER_ADDRESS
import hashlib

def run_seed():
    print("[*] Initializing Doctor Token SQLite Database Schema...")
    init_db()

    print("[*] Seeding Genesis Protocol Accounts...")
    # Seed sample miners
    m1 = register_user("DrCryptoMiner", "miner1@doctortoken.io", "Doctor@2026", "0x3A2B1C9902FFb39a48Bcf32289DaBc9876543210")
    m2 = register_user("AliAhmed_Node", "ali.founder@doctortoken.io", "AliDoctorFounder2026!", FOUNDER_ADDRESS)
    m3 = register_user("VioletPoolMaster", "violet@doctortoken.io", "VioletVaultSecure#99", VIOLET_ADDRESS)

    print("[*] Seeding Historical Proof-of-Work Blocks...")
    blocks = [
        (133743, "0000a4b79c32f810df66810cba483769910ab31e8c71b65e902b8d00234a10e7", 145.2),
        (133744, "0000f912e8bc3704ba391cd79b431e50fa918b93901baef4812f8610cc91823a", 152.0),
        (133745, "0000c01a9df8326e01bc7291a84f3e6a0d819b917300c0ab5821c900e84b8109", 168.4),
        (133746, "0000781fa00b392cd8e018aa49bb29c1097fa6201bba8009ca41982635fe8912", 175.1),
    ]

    for nonce, blk_hash, hr in blocks:
        try:
            record_mined_block(
                user_id=1,
                username="DrCryptoMiner",
                wallet_address="0x3A2B1C9902FFb39a48Bcf32289DaBc9876543210",
                nonce=nonce,
                block_hash=blk_hash,
                hashrate_mhs=hr
            )
        except Exception as e:
            pass

    print("[SUCCESS] Database seeded successfully!")
    print(f" -> Founder: Ali Ahmed")
    print(f" -> Pranthy Address: {PRANTHY_ADDRESS}")
    print(f" -> Violet Address:  {VIOLET_ADDRESS}")
    print(f" -> Founder Address: {FOUNDER_ADDRESS}")

if __name__ == '__main__':
    run_seed()
