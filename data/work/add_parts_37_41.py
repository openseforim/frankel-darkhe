import io
p = "scripts/config.py"
s = open(p, encoding="utf-8").read()
old = '''         ["p312+1"] + _pages(313, 324) + ["p325-1"]),
})'''
new = '''         ["p312+1"] + _pages(313, 324) + ["p325-1"]),
    37: ("Chapter Five: The books useful for understanding the Mishnah; the Tosefta and the halakhic midrashim",
         "The Tosefta; Mekhilta, Sifra and Sifrei; the baraita",
         ["p325+1"] + _pages(326, 333) + ["p334-1"]),
    38: ("The Aramaic Targums, the Septuagint and Josephus",
         "What the Aramaic Targums, the Septuagint and Josephus give for the understanding of the Mishnah",
         ["p334+1", "p335", "p336", "p337-1"]),
    39: ("The commentaries on the Mishnah: Rav Hai Gaon and Maimonides",
         "The books that explain the Mishnah; the commentary of Rav Hai on Seder Tahorot; the commentary of "
         "Maimonides",
         ["p337+1"] + _pages(338, 349) + ["p350-1"]),
    40: ("The commentaries on the Mishnah: from R. Samson of Sens to R. Obadiah of Bertinoro",
         "R. Samson of Sens, R. Isaac ben Melchizedek, R. Abraham ben David, Rav Shemaiah, R. Meir of Rothenburg, "
         "R. Asher, R. Obadiah of Bertinoro; the later commentaries and the translations",
         ["p350+1"] + _pages(351, 361)),
    41: ("Additions and table of errata",
         "Frankel's additions to the book and his table of errata",
         _pages(362, 364)),
})'''
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="").write(s)
