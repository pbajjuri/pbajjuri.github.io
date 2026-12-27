---
title: "How Two Strangers Share a Secret in Public: Diffie-Hellman and RSA"
date: 2026-12-25
draft: false
readingTime: 15  # leaves out "Try it yourself" and the appendix
tags: [cryptography, security, tls]
summary: "The core ideas behind Diffie-Hellman and RSA, two foundations of modern cryptography, using numbers small enough to check by hand."
---

{{< katex >}}

Your browser regularly connects to servers it has never met, over a network where anyone in between might be listening. To keep things like your passwords private, the two of them scramble everything they send. That takes a **secret key**: a very large number that both sides use to scramble and unscramble messages. Without it, a listener sees only gibberish.

But the browser and the server have never met, so they have to agree on that key over the same network the listeners are on.

**How do you agree on a secret when everything you say is overheard?**

Two ideas from the 1970s answer that, both named after the people who published them: **Diffie-Hellman** *(Whitfield Diffie and Martin Hellman)* and **RSA** *(Ron Rivest, Adi Shamir and Leonard Adleman)*. We'll work through both with numbers small enough to check by hand. Real ones can be hundreds of digits long.

## The problem: sharing the key

Imagine Alice wants to send Bob a private message over the internet. *(Alice and Bob are the traditional names in cryptography. Think of them as your browser and a website.)*

Her message passes through machines neither of them controls: the café Wi-Fi, the internet provider, and more. An eavesdropper, usually called Eve, could be reading at any of them.

So Alice scrambles the message before sending it, which is called **encryption**. To a computer, a message is already just numbers *("H" is stored as 72, for example)*. Encryption uses maths to mix those numbers with the key, so the result looks random. Think of it as a locked box: Eve can see it go past, but can't read what's inside without the key.

Bob needs the same key to open it. When both sides use one shared key, it's called **symmetric encryption**. It's fast, so once both sides have the key, they use it for everything they send.

But how does Bob get the key? If Alice sends it the same way, Eve can copy it.

## The trick: easy one way, hard to undo

Mixing two colours of paint takes seconds. Separating them again is close to impossible. Cryptography uses the maths version of that: a **one-way function**.

Both ideas also use **modular arithmetic**, which is how a clock counts. On a 12-hour clock, 5 hours after 9 is 2, not 14. You divide by 12 and keep the remainder, written \(14 \bmod 12 = 2\). The number you wrap around at, here 12, is called the **modulus**.

Each idea has its own one-way function. Let's start with Diffie-Hellman's.

## Idea 1: Diffie-Hellman, agreeing on a secret

Diffie-Hellman's one-way function is raising a number to a power on a clock. Here are the powers of 3, first as ordinary numbers, then wrapping around at 17:

| Power | \(3^1\) | \(3^2\) | \(3^3\) | \(3^4\) | \(3^5\) | \(3^6\) | \(3^7\) | \(3^8\) |
|---|---|---|---|---|---|---|---|---|
| **Ordinary result** | 3 | 9 | 27 | 81 | 243 | 729 | 2187 | 6561 |
| **mod 17** | 3 | 9 | 10 | 13 | 5 | 15 | 11 | 16 |

The first two are smaller than 17, so they stay the same. 27 goes past 17, so it wraps around to \(27 - 17 = 10\). For 81, you go round four times *(4 × 17 = 68)*, and 13 is left over.

The ordinary results keep growing, so their size gives away the power. The wrapped ones jump around, so they don't.

- **Forward is easy:** if you know the power, a computer gets the answer quickly, even when the power is hundreds of digits long. For example, \(3^{15} \bmod 17\) is 6.
- **Backward is hard:** if you only see the answer, say 12, what power of 3 could have given it? With a modulus of 17 you can try them all. With a carefully chosen modulus hundreds of digits long, there are far too many to try, and there's no publicly known practical shortcut.

Going backward is called the **discrete logarithm problem**.

Now Alice and Bob can use it. They publicly agree on 3 and 17. *(These are just small numbers that work well together.)* Eve hears this, and that's fine. Then each picks a private number, and they swap results:

{{< dh-exchange >}}

Both end up with **10**, which was never sent. It works because the order of the powers doesn't matter: \((3^{13})^{15} = (3^{15})^{13}\).

In paint terms, each adds a secret colour to the same starting colour, they swap mixtures, and each adds their secret colour again. Both finish with the same mix.

For Eve to get 10, the only publicly known practical way is to find one of the private numbers, which means undoing the one-way function.

Alice and Bob haven't sent any message yet, but they can now use this shared secret to make the key for the locked box.

## Idea 2: RSA, a lock anyone can close

In the exchange above, Alice and Bob both had to take part before either could send anything. If Bob hears from thousands of people, he has to do that with each of them.

RSA takes a different approach: Bob makes one pair of keys, once, and uses it with everyone. Think of the **public key** as an open padlock that he hands out freely, and the **private key** as the only key that opens it. Anyone can lock a message for him without arranging anything first, but only he can open it.

Because the two keys are different, this is called **asymmetric encryption**, or public-key encryption. It's much slower than symmetric encryption, so people don't usually lock whole messages with it. Instead, Alice can make up a fresh shared key, lock just that with Bob's padlock, and send it to him. Then they use fast symmetric encryption for everything else.

How can one key undo what another did? Go back to colours, but with light instead of paint. Every colour of light has an opposite, and adding the two together gives plain white.

- Bob picks a private colour, red, and publishes its opposite, cyan.
- Alice adds cyan to her secret colour, yellow, and sends the mixture.
- Bob adds red. It cancels the cyan, leaving Alice's yellow.

With real colours, Eve could easily work out the opposite of cyan. RSA needs opposites that are hard to find unless you know a secret. That secret is called a **trapdoor**, and Bob's trapdoor is a pair of prime numbers.

**Prime numbers** are numbers like 2 and 11 that divide evenly only by 1 and themselves. Every whole number above 1 is either prime or breaks down into exactly one set of primes. For example, 22 is 2 × 11 and nothing else.

That gives us another one-way function. Multiplying two primes is easy. Finding them again from a result hundreds of digits long is extremely hard. A laptop can factor a 12-digit number almost instantly, but a [270-digit one](https://en.wikipedia.org/wiki/RSA_numbers#RSA-896), factored in September 2026, took up to 2,048 graphics processors running for about 10 days.

We need one more term. Two numbers are **co-prime** if they share no factor except 1. For example, 8 and 15 are co-prime, even though neither is prime. 10 and 15 aren't, because both divide by 5.

### Making the lock and key

**What are we trying to do?** Bob needs to make his pair of keys: a public one that locks and a private one that unlocks. In RSA, each key is built around a power. The public key has a public power, \(e\), and the private key has a private power, \(d\).

Call Alice's message \(m\). She locks it by raising it to the power \(e\), and Bob unlocks the result by raising that to the power \(d\). Raising to one power and then another multiplies the powers, so together they've computed:

\((m^e)^d = m^{e \times d}\)

For Bob to read the message, this has to come out as \(m\) again. So to make a pair of keys that work together, Bob has to answer one question: **which powers bring a number back to itself?** Ordinary powers only keep growing, so they never come back. On a clock they wrap around, as we saw in idea 1, so they can. But Bob needs a clock where only he can work out those powers, not Eve.

**1. Build the clock.** Bob multiplies two secret primes, 2 and 11, to get **22**, the size of his clock *(its modulus)*. Everyone can see the 22, but only he knows the primes. That's what will give him an advantage in the next step.

**2. Find how many steps bring you back.** Say the message is 13. Keep multiplying by 13 on this clock, and you go round in a loop that brings you back to 13:

{{< diagram src="img/rsa-loop.svg" alt="Powers of 13 on a clock of size 22 form a loop of 10 stops: 13, 15, 19, 5, 21, 9, 7, 3, 17, 1, then back to 13. Locking uses the public power 3: 13 to the power 3, mod 22, is 19. Unlocking uses the private power 7: 19 to the power 7, mod 22, is 13. Together that is power 21, which is two laps plus one, so it is back at 13." >}}

One full lap is 10 steps, and this works for every message on this clock: **start anywhere, and 10 steps brings you back.** *(Some messages go round a shorter loop, but it fits into 10 a whole number of times.)*

The 10 is how many numbers on the clock are co-prime with 22: 1, 3, 5, 7, 9, 13, 15, 17, 19 and 21. With real, huge numbers, nobody could count them one by one. But Bob knows his two primes, so he has a shortcut: take 1 away from each, then multiply.

\((2-1) \times (11-1) = 10\)

Eve doesn't know the primes, so she can't use the shortcut. That's Bob's trapdoor at work. *(Mathematicians call this count **phi**, and this [two-minute video](https://www.youtube.com/watch?v=qa_hksAzpSg) shows where the shortcut comes from.)*

**So which powers give the message back?** The message itself is \(m^1\). Each full lap adds 10 to the power and lands on \(m\) again. On Bob's clock:

\(m^1 = m^{11} = m^{21} = m^{31} = \dots\)

So Bob needs \(e \times d\) to be **some full laps, plus the 1 we started with**.

**3. Pick the public power, \(e\).** Bob chooses **3**. Not every number works here. If he chose 4, then \(4 \times d\) would always be even, so it could never be 11, 21 or 31, and no private power would unlock the message. To avoid this, \(e\) must be co-prime with the lap, 10.

**4. Find the private power, \(d\).** He needs \(3 \times d\) to be 11, 21, 31... The first that works is \(3 \times 7 = 21\), so \(d\) is **7**. In the colour example, 3 is the cyan and 7 is the red that cancels it.

Bob publishes **3 and 22**, his public key, and keeps **7**, his private key. He keeps the primes and the lap secret too, because anyone who knew them could work out the 7.

### Locking and unlocking a message

Now Alice can send Bob her message, 13. A message has to be smaller than the clock size, 22, which is another reason real clocks are huge.

- Alice locks it with the public power: \(13^{3} \bmod 22 = 19\)
- Bob unlocks it with his private power: \(19^{7} \bmod 22 = 13\)

Together, that's \(13^{3 \times 7} = 13^{21}\): two full laps plus 1, so it's 13 again.

Here's the whole exchange, with who knows what:

{{< rsa-exchange >}}

The only publicly known practical way to get 7 is to find the primes first. That's easy for 22. But real RSA keys usually use a clock size of at least 2,048 bits, which is a number 617 digits long, and there's no publicly known practical way to split one that big with today's computers.

### Signing a message

Locking keeps a message secret. But how does Alice know that a message really came from Bob, and not from Eve pretending to be him? He can **sign** it with his private key, which only he has, and anyone can check the signature with his public key.

Say his message is 9. He signs it with his private power: \(9^{7} \bmod 22 = 15\). Then he sends Alice both numbers: the message, 9, and the signature, 15. Anyone can check the 15 with his public power: \(15^{3} \bmod 22 = 9\), which matches the message. *(It works for the same reason as before: \(7 \times 3\) is 21, two full laps plus 1.)*

In our tiny example, Eve could work out Bob's 7 and sign as him. Huge numbers stop that. But there's also a way to fake a signature by working backwards from it *(there's an example in the [appendix](#appendix-faking-a-signature-backwards))*, so real systems add a few safety steps before signing. With both in place, only Bob can produce his signature. A signature doesn't hide the message. It shows who the message came from.

A signature also shows if the message has been changed. Say Eve swaps Bob's 9 for a 5 but leaves the signature as 15. Alice checks it and gets 9, not 5, so she knows something is wrong. To fool her, Eve would need the right signature for 5, and making that takes Bob's private key.

There's one catch: Alice has to be sure that the public key she's using is really Bob's, and not one that Eve swapped in. On the web, companies called **certificate authorities** vouch for that. They sign a **certificate**, a small file that says which public key belongs to which website.

## What if the secret is easy to guess?

All of this only works if nobody can guess the private numbers. In October 2026, someone did.

At the time, eMudhra, an Indian company, was one of those certificate authorities, trusted by browsers to vouch that a website is who it says it is. It vouched by signing, just as Bob did above.

A researcher found that eight of its private keys were tiny. They should have been more than 100 digits long. Instead, all eight were below 256, and one was [simply the number 4](https://blog.hboeck.de/archives/910-How-I-almost-found-the-eMudhra-d4-Private-Key.html).

A key that small is easy to find by trying every possibility. Go back to our Diffie-Hellman example, where everyone knows the starting number, 3, and the modulus, 17. Say someone sends 16. Try each power of 3 in turn: 3, 9, 10, 13, 5, 15, 11, 16. The eighth one matches, so their private number is 8. The real keys used a different kind of maths, called *elliptic curves*, instead of plain powers, but the attack is the same: the starting point is public, so you try 1, 2, 3, 4... until the result matches.

Six of the eight could sign website certificates. Anyone who worked one out could have created certificates that browsers would accept for *any* website. Firefox blocked those six within [about three hours](https://bugzilla.mozilla.org/show_bug.cgi?id=2083449) of Mozilla receiving the report. Mozilla has since [removed](https://bugzilla.mozilla.org/show_bug.cgi?id=2084101) the eMudhra certificate that made Firefox trust them, and eMudhra has [said](https://emudhra.com/en/press-release/emudhra-to-exit-global-ssl-tls-certificate-business) it's leaving the public website certificate business.

The maths wasn't at fault. According to [eMudhra's incident report](https://bugzilla.mozilla.org/show_bug.cgi?id=2083449), the keys were generated correctly, but a bug in a custom Python script kept only the first byte of each one, and a single byte can't go above 255. The tiny keys still produced valid signatures, so the problem went unnoticed for well over a year.

So private numbers have to be huge, so that nobody can try them all, and based on random choices, so that nobody can predict them.

## Try it yourself

```python
# Diffie-Hellman
alice_sends = pow(3, 15, 17)      # 6
bob_sends = pow(3, 13, 17)        # 12
print(pow(bob_sends, 15, 17))     # 10, Alice's result
print(pow(alice_sends, 13, 17))   # 10, Bob's result

# RSA
locked = pow(13, 3, 22)           # 19
print(pow(locked, 7, 22))         # 13, the original message
```

This is only for learning. For anything real, use a trusted library.

To code it yourself, try LeetCode's [Super Pow](https://leetcode.com/problems/super-pow/) *(the easy direction: powers on a clock)* and [Smallest Value After Replacing With Sum of Prime Factors](https://leetcode.com/problems/smallest-value-after-replacing-with-sum-of-prime-factors/) *(the hard direction: factoring)*.

## What's used today

The same two jobs still need doing, but the tools have moved on. You use them every time you open an HTTPS website, through a protocol called **TLS** that secures the connection. For example:

- **Agreeing on a secret:** Diffie-Hellman is still used, but usually with points on an *elliptic curve* instead of plain powers. It's the same idea with much smaller numbers. A common version is **X25519**.
- **Signing:** RSA is still used, with keys of at least 2,048 bits. **ECDSA** does the same job with elliptic curves.

**Why did TLS stop using RSA to send keys?** In older versions, your browser could lock a shared key with the server's RSA key, just as Alice did. But a server's RSA key often stays the same for months or longer, and if it ever leaked, anyone who had recorded that old traffic could unlock all of it. With Diffie-Hellman, both sides pick new private numbers for each connection and delete them afterwards. The shared secret itself is never sent, so a recording doesn't contain it, and there's no long-lasting key that could unlock it later. This protection for past conversations is called **forward secrecy**.

**What's changing now?** A powerful enough quantum computer could undo both of our one-way functions, and in December 2026 the US government [said](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) that AI companies had found weaknesses in some of today's cryptography, without saying which. Neither is known to be a widespread threat yet, but traffic recorded now could be decrypted later. So websites are moving to methods built on different maths, such as **ML-KEM**, which many connections already use alongside X25519.

## Next: putting it together in TLS

There's still one problem. Alice agreed on a secret with someone, but how does she know it was *Bob*? Eve could sit in the middle, run a separate exchange with each of them, and read everything. It's the same catch we saw with Bob's public key.

TLS solves this by combining the ideas in this post:

1. **Diffie-Hellman** creates a fresh shared secret.
2. **A certificate and a signature** show who is on the other end.
3. **Symmetric encryption**, such as AES, protects the actual data using keys made from that secret.

In a future post, I'll follow one real connection through those steps.

## Appendix: faking a signature backwards

Normally, Bob starts with a message and works out its signature. Eve can go the other way, using only his public key:

1. She picks any number as the signature, say 5.
2. She applies Bob's public power: \(5^{3} \bmod 22 = 15\).
3. She tells Alice that Bob sent the message 15, with the signature 5.

Alice checks the 5, gets 15, and it matches, even though Bob never signed anything. Huge numbers don't prevent this, because Eve never needed Bob's private key.

The weakness is that Eve can't choose the message. She has to take whatever number comes out. So real systems first turn the message into a fixed-length fingerprint, called a **hash**, and put it into a set pattern before signing. Alice checks the pattern, and that the fingerprint matches the message. A number that Eve got by working backwards would almost never pass.

## Further reading

**Start here**

- Art of the Problem: [Diffie-Hellman Key Exchange](https://www.youtube.com/watch?v=YEBfamv-_do) and [RSA Encryption](https://www.youtube.com/watch?v=wXB-V_Keiu8), the videos that inspired this post
- Cloudflare: [A (Relatively Easy To Understand) Primer on Elliptic Curve Cryptography](https://blog.cloudflare.com/a-relatively-easy-to-understand-primer-on-elliptic-curve-cryptography/)

**Go deeper**

- The original papers: [New Directions in Cryptography](https://ee.stanford.edu/~hellman/publications/24.pdf) *(Diffie and Hellman, 1976)* and [the RSA paper](https://people.csail.mit.edu/rivest/Rsapaper.pdf) *(Rivest, Shamir and Adleman, 1978)*
- [The Illustrated TLS 1.3 Connection](https://tls13.xargs.org/), a real connection explained byte by byte
- The standards: [RFC 9846](https://www.rfc-editor.org/rfc/rfc9846.html) *(TLS 1.3)* and [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) *(ML-KEM)*
