using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class CycleJourNuit : MonoBehaviour
{

    [SerializeField] private float progression =0.0f;
    public float Progression => progression;
    [SerializeField] private float plafond =0.3f;
    [SerializeField] private float vitesse =0.05f;

// soleil
    [SerializeField] private float angleDebutSoleil =25.0f;
    [SerializeField] private float angleFinSoleil =-15.0f;
    [SerializeField] private Gradient couleurSoleil;
    [SerializeField] private AnimationCurve intensiteSoleil;
    [SerializeField] private Light Soleil;
    private float angleSoleil =0.0f;
    private float angleYSoleil =0.0f;
// lune
    [SerializeField] private Gradient couleurAmbiante;
    [SerializeField] private float angleDebutLune =-10.0f;
    [SerializeField] private float angleFinLune =45.0f;
    [SerializeField] private Gradient couleurLune;
    [SerializeField] private AnimationCurve intensiteLune;
    [SerializeField] private Light Lune;
    [SerializeField] private Transform T_Lune;
    private float angleLune =0.0f;
    private float angleYLune =0.0f;

//ciel
    [SerializeField] private Gradient couleurCielBas;
    [SerializeField] private Gradient couleurCielHaut;
    [SerializeField] private AnimationCurve intensiteReflets;
    [SerializeField] private AnimationCurve densiteBrume;

//pluie
    [SerializeField] private ParticleSystem pluie;
    [SerializeField] private AnimationCurve intensitePluie;
    // Start is called before the first frame update
    void Start()
    {
        angleYSoleil = transform.eulerAngles.y;
        angleYLune = T_Lune.eulerAngles.y;
    }
    public void DefinirPlafond(float nouveauPlafond)
    {
        plafond=Mathf.Max(plafond, nouveauPlafond);
    }
    // Update is called once per frame
    void Update()
    {
        //Calcul progression du soleil
        progression = Mathf.MoveTowards(progression,plafond,vitesse*Time.deltaTime);
        //Calcul angle soleil et affectation a l'objet
        angleSoleil = Mathf.Lerp(angleDebutSoleil, angleFinSoleil, progression);
        transform.rotation = Quaternion.Euler(angleSoleil, angleYSoleil, 0);
        //couleur et intensité du soleil en fonction de la progression
        Soleil.color = couleurSoleil.Evaluate(progression);
        Soleil.intensity = intensiteSoleil.Evaluate(progression);
        //couleur ambient
        RenderSettings.ambientLight = couleurAmbiante.Evaluate(progression);

        //Calcul angle lune et affectation a l'objet
        angleLune = Mathf.Lerp(angleDebutLune, angleFinLune, progression);
        T_Lune.rotation = Quaternion.Euler(angleLune, angleYLune, 0);
        //couleur et intensité du lune en fonction de la progression
        Lune.color = couleurLune.Evaluate(progression);
        Lune.intensity = intensiteLune.Evaluate(progression);

        RenderSettings.reflectionIntensity = intensiteReflets.Evaluate(progression);

        //choix de la couleur du ciel en fonction de la progression
        RenderSettings.skybox.SetColor("_CouleurBas", couleurCielBas.Evaluate(progression));
        RenderSettings.skybox.SetColor("_CouleurHaut", couleurCielHaut.Evaluate(progression));
        //placement de la lune et du soleil dans le ciel
        RenderSettings.skybox.SetVector("_DirLune", -T_Lune.forward);
        RenderSettings.skybox.SetVector("_DirSoleil", -transform.forward);
        RenderSettings.skybox.SetColor("_CouleurDisqueSoleil", couleurSoleil.Evaluate(progression));

        RenderSettings.fogColor=couleurCielBas.Evaluate(progression);
        RenderSettings.fogDensity=densiteBrume.Evaluate(progression);
        //choix de la source de lumiere
        if (Soleil.intensity > Lune.intensity)
        {
            RenderSettings.sun=Soleil;
        }
        else
        {
            RenderSettings.sun=Lune;
        }
        //pluie
        var emission = pluie.emission;
        emission.rateOverTime = intensitePluie.Evaluate(progression);
    }
}
