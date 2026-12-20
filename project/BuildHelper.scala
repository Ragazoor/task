import sbt.Keys._
import sbt.{ CrossVersion, ThisBuild }
import sbtbuildinfo.BuildInfoKeys._
import sbtbuildinfo._

object BuildHelper {
  private val Scala212 = "2.12.18"
  private val Scala213 = "2.13.18"
  private val Scala3   = "3.3.8"

  private val stdOptions     = Seq(
    "-encoding",
    "UTF-8",
    "-feature",
    "-unchecked",
    "-deprecation",
    "-Xfatal-warnings",
    "-language:higherKinds",
    "-language:existentials"
  )
  private val stdOpts213And3 = Seq(
    "-Wunused:privates",
    "-Wunused:imports",
    "-Wunused:params",
    "-Wvalue-discard"
  )

  private val stdOpts3 = Seq(
    "-explain-types"
  )

  private val stdOpts213 = Seq(
    "-Ywarn-numeric-widen",
    "-Ywarn-value-discard",
    "-Xlint:_,-type-parameter-shadow",
    "-explaintypes",
    "-Yrangepos",
    "-Wunused:patvars",
    "-Xlint:-infer-any"
  )

  private val stdOptsUpto212 = Seq(
    "-Ywarn-numeric-widen",
    "-Ywarn-value-discard",
    "-Xlint:_,-type-parameter-shadow",
    "-explaintypes",
    "-Yrangepos",
    "-Xfuture",
    "-Ypartial-unification",
    "-Ywarn-nullary-override",
    "-Yno-adapted-args",
    "-Ywarn-inaccessible",
    "-Ywarn-nullary-unit",
    "-Ywarn-unused-import",
    "-Xlint:-infer-any"
  )

  private def extraOptions(scalaVersion: String) =
    CrossVersion.partialVersion(scalaVersion) match {
      case Some((3, _))  => stdOpts3 ++ stdOpts213And3
      case Some((2, 13)) => stdOpts213 ++ stdOpts213And3
      case Some((2, 12)) =>
        Seq(
          "-opt-warnings",
          "-Ywarn-extra-implicit",
          "-Ywarn-unused:_,imports",
          "-Ywarn-unused:imports",
          "-opt:l:inline",
          "-opt-inline-from:<source>"
        ) ++ stdOptsUpto212
      case _             =>
        Seq("-Xexperimental") ++ stdOptsUpto212
    }

  def buildInfoSettings(packageName: String) =
    Seq(
      buildInfoKeys    := Seq(
        BuildInfoKey(name),
        BuildInfoKey(version),
        BuildInfoKey(scalaVersion),
        BuildInfoKey(sbtVersion),
        BuildInfoKey(isSnapshot)
      ),
      buildInfoPackage := packageName,
      buildInfoObject  := "BuildInfo"
    )

  def stdSettings(prjName: String) =
    Seq(
      name                     := s"$prjName",
      crossScalaVersions       := Seq(Scala213, Scala3),
      ThisBuild / scalaVersion := Scala213,
      scalacOptions            := stdOptions ++ extraOptions(scalaVersion.value),
      incOptions ~= (_.withLogRecompileOnMacro(false))
    )
}
