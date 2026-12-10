// SPDX-License-Identifier: MIT
import java.io.File
import java.nio.file.Files
import java.security.MessageDigest
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

private fun hash(s: String): String =
    MessageDigest.getInstance("SHA-256").digest(s.toByteArray()).joinToString("") { "%02x".format(it) }

private fun testZip(parent: File, entries: Map<String, String>): File {
    val f = Files.createTempFile(parent.toPath(), "case-", ".zip").toFile()
    ZipOutputStream(f.outputStream()).use { zip ->
        entries.forEach { (name, payload) ->
            zip.putNextEntry(ZipEntry(name))
            zip.write(payload.toByteArray())
            zip.closeEntry()
        }
    }
    return f
}

private fun rejects(name: String, run: () -> Unit) {
    val result = runCatching(run)
    check(result.isFailure) { "Accepted invalid input: $name" }
}

fun main() {
    val root = Files.createTempDirectory("sov-data-zip-tests").toFile()
    try {
        val abc = DataEntry(3, hash("abc"))
        val index = mapOf("a/b.txt" to abc)
        val good = testZip(root, mapOf("a/b.txt" to "abc"))
        val digest = MessageDigest.getInstance("SHA-256").digest(good.readBytes())
            .joinToString("") { "%02x".format(it) }
        verifyArchive(good, good.length(), digest)
        rejects("archive digest") { verifyArchive(good, good.length(), hash("wrong")) }
        rejects("archive size") { verifyArchive(good, good.length()+1, digest) }
        val staged = extractDataZip(good, root, index, 3)
        check(staged.resolve("a/b.txt").readText() == "abc")
        check(staged.deleteRecursively())
        for (name in listOf("../outside", "/absolute", "a/../b.txt", "a\\b.txt", "a//b.txt", "a/")) {
            rejects("unsafe path: $name") { extractDataZip(testZip(root, mapOf(name to "abc")), root, index, 6) }
        }
        rejects("unlisted member") {
            extractDataZip(testZip(root, mapOf("a/b.txt" to "abc", "extra.txt" to "abc")), root, index, 6)
        }
        rejects("missing member") { extractDataZip(testZip(root, emptyMap()), root, index, 3) }
        rejects("entry too long") { extractDataZip(testZip(root, mapOf("a/b.txt" to "abcd")), root, index, 6) }
        rejects("entry hash") { extractDataZip(testZip(root, mapOf("a/b.txt" to "abd")), root, index, 3) }
        rejects("total size") {
            extractDataZip(testZip(root, mapOf("a/b.txt" to "abc", "c.txt" to "abc")),
                root, index + ("c.txt" to abc), 5)
        }
        check(root.listFiles()!!.none { it.name.startsWith(".incoming-") }) { "Left a failed install stage" }
        println("Data ZIP: 13 JVM checks passed; Android behavior not tested.")
    } finally {
        root.deleteRecursively()
    }
}
