using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class PorteMain : MonoBehaviour
{
    [SerializeField] private Transform poignee;
    [SerializeField] private float angleMin=-110.0f;
    [SerializeField] private float angleMax=110.0f;
    private Quaternion rotationDepart;
    private Vector3 directionFerme;
    private Transform main;
    private float decalage = 0.0f;
    private float angleActuel = 0.0f;



public float AngleMain()
{
    Vector3 directionMain = Vector3.ProjectOnPlane(main.position - transform.position, Vector3.up);
    return Vector3.SignedAngle(directionFerme, directionMain, Vector3.up);
}
    public void Prendre(SelectEnterEventArgs args)
    {
        
        main = args.interactorObject.GetAttachTransform(args.interactableObject);
        Debug.Log("Prise : " + main.name);
        decalage = AngleMain() - angleActuel;
    }
    
    public void Lacher()
    {
        main=null;
    }
    // Start is called before the first frame update
    void Start()
    {
        rotationDepart=transform.rotation;
        directionFerme = Vector3.ProjectOnPlane(poignee.position - transform.position, Vector3.up);
    }

    // Update is called once per frame
    void Update()
    {
        if (main != null)
        {
            angleActuel = Mathf.Clamp(AngleMain() - decalage, angleMin, angleMax);
        }
        transform.rotation = Quaternion.AngleAxis(angleActuel, Vector3.up) * rotationDepart;
    }
}
